#!/usr/bin/env python3
"""Normalize Solano County Public Works CPRA release (2020-2026).

Inputs (passed via --src):
  - Monthly Pesticide Reports/Solano County Public Works 2020-2026 PURs.xlsx
  - Monthly Pesticide Reports/2020..2026/*.pdf
  - Herbicide Application Logs/Roadside 2024..2026/*.pdf
  - Recommendations/2020..2026/*.pdf (context only)
  - Procurement/*.pdf (context only)
  - Herbicide Application Guideline.pdf (context only)

Deduplication against DPR PUR:
  - 2020-2025 monthly non-ag reports (Permit 4800284, 195 rows in public.applications
    under owner 48194800284 / 48214800284 / 48234800284 / 48254800284) are already in
    public.applications as unmapped source='pur' rows. We do NOT duplicate them;
    instead we enrich them (method='ground', land_type='roadside') and place the
    3 July 2025 rows using the dated Roadside Application Sheet road list.
  - 2026 monthly non-ag reports (29 product-month lines, 144 reported applications)
    plus the May 21, 2026 Roadside Application Sheet (3 product lines, 3 applications,
    omitted from the blank 5-2026 MSPUR PDF) are emitted as 32 new 2026 rows.

Privacy: strips all staff/applicator/PCA names, emails, phones, license numbers,
street addresses, and free-text comments.
"""

import argparse
import csv
import hashlib
import json
import re
import subprocess
from pathlib import Path

import openpyxl

COUNTY = "Solano"
REGION = "sacramento-valley"
SOURCE = "cpra-solano-pw"
OWNER_2026 = "SOLANO COUNTY PUBLIC WORKS"
PERMIT = "4800284"

# Verified road-cluster midpoints for the 3 filled dated Roadside Application Sheets
ROAD_CLUSTERS = {
    "2025-07": {
        "date": "07/03/2025",
        "lat": 38.4710,
        "lon": -121.8733,
        "acres": 62.73,
        "loc_quality": "low-corridor-midpoint",
        "corridor": "Putah Creek / Fox / Midway / Webber roads (Dixon-Winters area)",
    },
    "2026-05": {
        "date": "05/21/2026",
        "lat": 38.3672,
        "lon": -122.0407,
        "acres": 19.83,
        "loc_quality": "low-corridor-midpoint",
        "corridor": "Vaca Valley / Bucktown / Peaceful Glen / Olivas / Gordon Valley / Clayton roads",
    },
    "2026-09": {
        "date": "09/09/2026",
        "lat": 38.3963,
        "lon": -121.9647,
        "acres": 18.36,
        "loc_quality": "low-corridor-midpoint",
        "corridor": "Oday / Winters / Tubbs / Quinn / Cherry Glen / Nelson / Lyon / Peabody / Olmo roads",
    },
}

# Adjuvant products that carry NULL active_ingredient and NULL amount in DPR PUR
PUR_ADJUVANTS = {
    "ACTIVATOR 90",
    "HASTEN-EA",
    "BRANDT NO FOAM A",
    "MSO CONCENTRATE WITH LECI-TECH",
    "FIRST CHOICE NO FOAM A",
    "LIBERATE",
}

# Exact AI lb/gal conversion factors verified from 2026 MSPUR XLSX rows
MAY_2026_RATES = {
    "Vastlan": ("VASTLAN", "TRICLOPYR CHOLINE", 51.058 / 9.15),
    "Lifeline": ("LIFELINE HERBICIDE", "GLUFOSINATE-AMMONIUM", 21.475 / 9.15),
    "Activator 90": ("ACTIVATOR 90", None, None),
}


def extract_non_inert_ai(row_dict):
    """Return (heaviest active ingredient, sum of AI pounds).

    INERT INGREDIENTS is skipped. A known ingredient with no weight keeps its
    name and returns a blank amount. Adjuvant products stay blank.
    """
    prod = str(row_dict.get("Product") or "").strip().upper()
    if prod in PUR_ADJUVANTS:
        return None, None
    best_name, best_lbs, total, known = None, None, 0.0, None
    seen = set()
    for i in range(1, 16):
        name = str(row_dict.get(f"AI-{i} Chem Name") or "").strip()
        if not name or name.upper() == "INERT INGREDIENTS":
            continue
        raw = row_dict.get(f"AI-{i} Pounds")
        if known is None:
            known = name.upper()
        if raw in (None, ""):
            continue
        lbs = round(float(raw), 6)
        key = (name.upper(), lbs)
        if key in seen:
            continue
        seen.add(key)
        total += lbs
        if best_lbs is None or lbs > best_lbs:
            best_name, best_lbs = name.upper(), lbs
    if best_name:
        return best_name, round(total, 6)
    if known:
        return known, None
    return None, None


def parse_roadside_may_2026(pdf_path: Path):
    txt = subprocess.run(
        ["pdftotext", "-layout", str(pdf_path), "-"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    rows = []
    idx = 0
    for mat_key, (prod_name, ai_name, rate_lb_gal) in MAY_2026_RATES.items():
        m = re.search(
            rf"^\s*{re.escape(mat_key)}\s+.*?\s+([\d.]+)\s+gallon\s+(\d+)",
            txt,
            re.M | re.I,
        )
        if not m:
            continue
        idx += 1
        gal = float(m.group(1))
        n_appl = int(m.group(2))
        lbs = round(gal * rate_lb_gal, 6) if rate_lb_gal else None
        cl = ROAD_CLUSTERS["2026-05"]
        rows.append(
            {
                "app_id": f"{SOURCE}:2026-05:roadside-sheet:{idx}",
                "source": SOURCE,
                "region": REGION,
                "date": cl["date"],
                "year": 2026,
                "lat": cl["lat"],
                "lon": cl["lon"],
                "county": COUNTY,
                "land_type": "roadside",
                "owner": OWNER_2026,
                "product": prod_name,
                "active_ingredient": ai_name or "",
                "amount": "" if lbs is None else lbs,
                "unit": "lbs",
                "method": "ground",
                "activity": "RIGHTS OF WAY",
                "project": "Roadside Application Sheet 2026-05-21",
                "status": "completed",
                "acres": cl["acres"],
                "loc_quality": cl["loc_quality"],
                "reported_applications": n_appl,
                "product_qty": gal,
                "product_unit": "Gallon",
            }
        )
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True, help="Path to Solano Public Works release folder")
    ap.add_argument("--out", default=".", help="Output directory")
    args = ap.parse_args()

    src = Path(args.src)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    # 1. Parse XLSX
    xlsx = src / "Monthly Pesticide Reports" / "Solano County Public Works 2020-2026 PURs.xlsx"
    wb = openpyxl.load_workbook(xlsx, data_only=True)
    ws = wb["MonthySummaryResults"]
    headers = [ws.cell(1, c).value for c in range(1, ws.max_column + 1)]

    rows_2026 = []
    summary_by_year = {}
    doc_line_counter = {}

    for r in range(2, ws.max_row + 1):
        d = {headers[c - 1]: ws.cell(r, c).value for c in range(1, ws.max_column + 1) if headers[c - 1]}
        dt = d.get("Month/Year")
        if not hasattr(dt, "year"):
            continue
        yr = dt.year
        prod = str(d.get("Product") or "").strip()
        if not prod:
            continue
        ai_name, ai_lbs = extract_non_inert_ai(d)
        n_appl = int(d.get("# Appl.") or 1)
        st = summary_by_year.setdefault(yr, {"rows": 0, "applications": 0, "lbs": 0.0})
        st["rows"] += 1
        st["applications"] += n_appl
        st["lbs"] += ai_lbs or 0.0

        if yr != 2026:
            continue

        doc = str(d.get("Document #") or f"2026-{dt.month:02d}").strip()
        doc_line_counter[doc] = doc_line_counter.get(doc, 0) + 1
        line_no = doc_line_counter[doc]
        ym = dt.strftime("%Y-%m")
        cl = ROAD_CLUSTERS.get(ym)

        rows_2026.append(
            {
                "app_id": f"{SOURCE}:{ym}:{doc}:{line_no}",
                "source": SOURCE,
                "region": REGION,
                "date": cl["date"] if cl else dt.strftime("%m/01/%Y"),
                "year": 2026,
                "lat": cl["lat"] if cl else "",
                "lon": cl["lon"] if cl else "",
                "county": COUNTY,
                "land_type": "roadside",
                "owner": OWNER_2026,
                "product": prod,
                "active_ingredient": ai_name or "",
                "amount": "" if ai_lbs is None else ai_lbs,
                "unit": "lbs",
                "method": "ground",
                "activity": str(d.get("Commodity") or "RIGHTS OF WAY").strip(),
                "project": f"MSPUR {doc}",
                "status": "completed",
                "acres": cl["acres"] if cl else "",
                "loc_quality": cl["loc_quality"] if cl else "unmapped-countywide",
                "reported_applications": n_appl,
                "product_qty": d.get("Quantity Used") or "",
                "product_unit": str(d.get("Quantity Units") or "").strip(),
            }
        )

    # Add May 21, 2026 Roadside Application Sheet (omitted from blank 5-2026 MSPUR PDF)
    may_pdf = src / "Herbicide Application Logs" / "Roadside 2026" / "5 May.pdf"
    may_rows = parse_roadside_may_2026(may_pdf)
    rows_2026.extend(may_rows)

    rows_2026.sort(key=lambda x: (x["date"], x["app_id"]))

    fieldnames = [
        "app_id", "source", "region", "date", "year", "lat", "lon", "county",
        "land_type", "owner", "product", "active_ingredient", "amount", "unit",
        "method", "activity", "project", "status", "acres", "loc_quality",
        "reported_applications", "product_qty", "product_unit",
    ]
    out_csv = out / "solano_pw_2026_applications.csv"
    with out_csv.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows_2026)

    # 2. Catalogue all 167 release files (privacy-clean)
    cat_rows = []
    counts_by_cat = {}
    for p in sorted(src.rglob("*")):
        if not p.is_file():
            continue
        rel = str(p.relative_to(src))
        top = rel.split("/")[0]
        if top == "Monthly Pesticide Reports":
            cat = "monthly_pesticide_report_xlsx" if p.suffix.lower() == ".xlsx" else "monthly_pesticide_report_pdf"
            role = "application_data_source"
        elif top == "Herbicide Application Logs":
            txt = subprocess.run(["pdftotext", "-layout", str(p), "-"], capture_output=True, text=True).stdout
            loc_m = re.search(r"Locations:\s*(.*?)\s*Comments:", txt, re.S)
            has_locs = bool(loc_m and loc_m.group(1).strip())
            if "Monthly Summary" in txt:
                cat = "roadside_log_monthly_summary"
                role = "summary_context"
            elif has_locs:
                cat = "roadside_log_dated_sheet"
                role = "location_and_application_source"
            else:
                cat = "roadside_log_blank_template"
                role = "zero_use_month"
        elif top == "Recommendations":
            cat = "pca_recommendation"
            role = "context_only"
        elif top == "Procurement":
            cat = "procurement"
            role = "context_only"
        else:
            cat = "guideline"
            role = "context_only"
        counts_by_cat[cat] = counts_by_cat.get(cat, 0) + 1
        cat_rows.append(
            {
                "relative_path": rel,
                "category": cat,
                "role": role,
                "sha256_12": hashlib.sha256(p.read_bytes()).hexdigest()[:12],
            }
        )

    cat_csv = out / "context_catalogue.csv"
    with cat_csv.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["relative_path", "category", "role", "sha256_12"])
        w.writeheader()
        w.writerows(cat_rows)

    summary = {
        "files_total": len(cat_rows),
        "files_by_category": counts_by_cat,
        "xlsx_by_year": {str(k): {**v, "lbs": round(v["lbs"], 3)} for k, v in sorted(summary_by_year.items())},
        "new_2026_rows": len(rows_2026),
        "new_2026_mapped_rows": sum(1 for r in rows_2026 if r["lat"] != ""),
        "new_2026_unmapped_rows": sum(1 for r in rows_2026 if r["lat"] == ""),
        "new_2026_reported_applications": sum(int(r["reported_applications"]) for r in rows_2026),
        "new_2026_lbs_ai": round(sum(float(r["amount"]) for r in rows_2026 if r["amount"] != ""), 3),
        "may_2026_sheet_rows": len(may_rows),
        "may_2026_sheet_lbs_ai": round(sum(float(r["amount"]) for r in may_rows if r["amount"] != ""), 3),
    }
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
