#!/usr/bin/env python3
"""Clean the Kings County Public Works and Parks monthly summary workbook.

Usage: python clean_kings_pw.py <MonthySummaryResults.xlsx>
Writes kings-pw-mspur-2021-2026.csv next to this script. Staff, submitter,
license and the search-criteria sheet are not copied.
"""
import csv, sys
from pathlib import Path
import openpyxl

KEEP = ["Permit #", "Permittee", "Month/Year", "Zero Use", "Product", "EPA Reg No",
        "Quantity Used", "Quantity Units", "# Appl.", "Commodity Code", "Commodity",
        "Treated Amount", "Treated Units", "Document #", "Rpt Status", "Sub Status"]
OUT = Path(__file__).resolve().parent / "kings-pw-mspur-2021-2026.csv"

def main(src):
    ws = openpyxl.load_workbook(src, read_only=True, data_only=True)["MonthySummaryResults"]
    rows = ws.iter_rows(values_only=True)
    hdr = [str(h) for h in next(rows)]
    n = 0
    with OUT.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(KEEP)
        for r in rows:
            d = dict(zip(hdr, r))
            if not d.get("Product"):
                continue
            vals = []
            for k in KEEP:
                v = d.get(k)
                if hasattr(v, "strftime"):
                    v = v.strftime("%Y-%m-%d")
                vals.append("" if v is None else str(v).strip())
            w.writerow(vals)
            n += 1
    print(n, "lines")

if __name__ == "__main__":
    main(sys.argv[1])
