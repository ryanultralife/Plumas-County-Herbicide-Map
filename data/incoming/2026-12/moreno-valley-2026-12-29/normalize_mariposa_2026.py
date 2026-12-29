#!/usr/bin/env python3
"""Build public.applications rows for the 2026 Mariposa Landscapes use log lines.

The log is the contractor's record of its work for the City of Moreno Valley.
Only 2026 lines with printed units are loaded; 2023-2025 lines stay reference
because CDPR PUR already holds the contractor's countywide rows for those years.
Pounds come from dpr-ai-rates.csv and must equal mariposa-line-pounds.csv.
Fields follow the Parks rows in normalize_moreno_valley.py.

Usage: python3 normalize_mariposa_2026.py
"""
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = "cpra-moreno-valley-mariposa"
COLS = ["app_id", "source", "region", "date", "year", "lat", "lon", "county", "land_type", "owner",
        "product", "active_ingredient", "amount", "unit", "method", "activity", "project", "status",
        "acres", "loc_quality"]
EXTRA = ["product_qty", "product_unit", "reg_no", "contractor_use_record_id"]


def read(name):
    with (HERE / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def main():
    rates = {(r["reg_no"], r["unit"]): r for r in read("dpr-ai-rates.csv")}
    ref = {(r["document"], r["line"]): r for r in read("mariposa-line-pounds.csv")}
    out = []
    for x in read("mariposa-use-log-2023-2026.csv"):
        ym = x["report_month"]
        if not ym.startswith("2026"):
            continue
        key = (x["document"], x["line"])
        if x["unit_basis"] != "printed" or x["pur_app_id"] or x["match_basis"] != "unlinked_2026_pur_not_available":
            raise SystemExit(f"unexpected 2026 line {key}")
        rt = rates[(x["reg_no"], x["unit"])]
        amt = round(float(x["quantity"]) * float(rt["lbs_ai_per_unit"]), 6)
        if amt != float(ref[key]["lbs_ai"]):
            raise SystemExit(f"pounds differ for {key}")
        out.append({
            "app_id": f"{SOURCE}:{ym}:{x['document']}:{x['line']}", "source": SOURCE,
            "region": "southern-california", "date": f"{ym[5:]}/01/{ym[:4]}", "year": ym[:4],
            "lat": "", "lon": "", "county": "Riverside", "land_type": "other", "owner": x["contractor"],
            "product": rt["product"], "active_ingredient": rt["active_ingredient"], "amount": amt,
            "unit": "lbs", "method": "", "activity": "30",
            "project": f"Contractor use log for City of Moreno Valley {x['document']} ({x['quantity']} {x['unit']})",
            "status": "completed", "acres": "", "loc_quality": "unmapped-countywide",
            "product_qty": x["quantity"], "product_unit": x["unit"], "reg_no": x["reg_no"],
            "contractor_use_record_id": f"moreno-valley:mariposa:{x['document']}:{x['line']}"})
    with (HERE / "mariposa-2026-inserted-rows.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLS + EXTRA, lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    print(len(out), round(sum(r["amount"] for r in out), 6))


if __name__ == "__main__":
    main()
