#!/usr/bin/env python3
"""Parse the Riverside County Flood Control and Water Conservation District
monthly summary pesticide use report PDFs into one CSV of product lines.

Usage: python parse_rcfcwcd_mspur.py <folder of 'MSPUR Non Ag Monthly ... .pdf'>
Needs pdftotext. Address and phone are not copied. The attached daily task
pages are a breakdown of the same monthly totals and are not parsed.
"""
import csv, re, subprocess, sys
from pathlib import Path

OUT = Path(__file__).resolve().parent / "rcfcwcd-mspur-2020-2026.csv"
COLS = ["permit", "document", "report_month", "submittal_status", "line", "reg_no",
        "product", "n_appl", "quantity", "unit", "commodity_code", "commodity"]
LINE = re.compile(r"^ *(\d+) +(\d+-\d+\S*)\s+(.+?)\s+(?:(\d+)\s+)?([\d.,]+)\s+(GA|OZ|QT|PT|LB|KG|ML|GR|LT|KI|PR|CC)\s+(\d+)\s+(.*?)\s*$")

def main(folder):
    out = []
    for p in sorted(Path(folder).glob("MSPUR Non Ag Monthly Pesticide Usage Report for *.pdf")):
        t = subprocess.run(["pdftotext", "-layout", str(p), "-"], capture_output=True,
                           text=True, check=True).stdout
        head = t.split("Ag Report")[0]
        doc = re.search(r"WEB\d+", head).group(0)
        st = re.split(r"\s{2,}", re.search(r"Submittal Status:\s*(.*)", head).group(1).strip())[0]
        h = re.search(r"(\d{7})\s+33 Riverside.*?(\d{1,2})/(\d{4})", head)
        lines = head.splitlines()
        for i, l in enumerate(lines):
            if not re.match(r"^ *\d+ +\d+-\d+", l):
                continue
            m = LINE.match(l)
            if not m:
                raise SystemExit(f"unparsed line in {doc}")
            prod = m.group(3)
            nxt = lines[i + 1].strip() if i + 1 < len(lines) else ""
            if nxt:
                prod += " " + nxt
            out.append([h.group(1), doc, f"{h.group(3)}-{int(h.group(2)):02d}", st, m.group(1),
                        m.group(2), prod, m.group(4) or "", m.group(5), m.group(6),
                        m.group(7), m.group(8)])
    out.sort(key=lambda r: (r[2], int(r[4])))
    with OUT.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(COLS)
        w.writerows(out)
    print(len(out), "lines")

if __name__ == "__main__":
    main(sys.argv[1])
