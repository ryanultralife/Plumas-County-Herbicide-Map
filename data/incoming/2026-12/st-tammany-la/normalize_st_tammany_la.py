#!/usr/bin/env python3
"""Normalize the Orkin service reports released for St. Tammany Parish, LA facilities.

Usage: python3 normalize_st_tammany_la.py INTAKE_DIR
Needs PyMuPDF and pdftotext.

Only the facility name is kept from the service address. Customer and contact
names, street addresses, phone numbers, emails, account and program numbers,
technician names, license numbers, signatures and free-text comments are dropped.
"""
import collections
import csv
import datetime
import glob
import hashlib
import json
import os
import re
import subprocess
import sys

import pymupdf

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE_KEY = "la_st_tammany_parish_structural_pest_control_2026"
STAGE_COLS = ["state_abbr", "source_key", "record_id", "year", "county", "operator", "activity",
              "chemical", "helicopter", "acres", "lat", "lon", "raw_props"]
FACILITIES = [
    (r"SAFE HAVEN TRAINING\s+CENTER", "Safe Haven Training Center", "Mandeville"),
    (r"SAFE HAVEN QUAD'S", "Safe Haven Quads A, B, C, D, E and G", "Mandeville"),
    (r"PUBLIC DEFENDERS OFFICE", "Public Defenders Office", "Covington"),
    (r"JUSTICE CENTER COMPLEX B\s+PARKING", "Justice Center Complex B Parking", "Covington"),
    (r"KOOP CAMPUS BLDG A", "Koop Campus Building A", "Mandeville"),
    (r"KOOP CAMPUS BLDG B", "Koop Campus Building B", "Mandeville"),
    (r"KOOP CAMPUS BLDG C", "Koop Campus Building C", "Mandeville"),
]
HEADS = ["Product Name", "Formulation", "Application Rate"]
UNITS = {"OUNCE(S)": "oz", "GALLON(S)": "gal", "POUND(S)": "lb"}


def text_lines(doc):
    out = []
    for page in doc:
        words = sorted(page.get_text("words"), key=lambda w: (round(w[1]), w[0]))
        cur, y = [], None
        for w in words:
            if y is None or abs(w[1] - y) > 2.5:
                if cur:
                    out.append(sorted(cur, key=lambda w: w[0]))
                cur, y = [w], w[1]
            else:
                cur.append(w)
        if cur:
            out.append(sorted(cur, key=lambda w: w[0]))
    return out


def join(line):
    return " ".join(w[4] for w in line)


def products(path):
    lines = text_lines(pymupdf.open(path))
    found, i = [], 0
    while i < len(lines):
        if not join(lines[i]).startswith("Product Name"):
            i += 1
            continue
        prod = {}
        for head in HEADS:
            assert join(lines[i]).startswith(head), (path, join(lines[i]))
            cols = []
            for w in lines[i]:
                if cols and w[0] - cols[-1][2] < 8:
                    cols[-1][1] += " " + w[4]
                    cols[-1][2] = w[2]
                else:
                    cols.append([w[0], w[4], w[2]])
            vals = [""] * len(cols)
            i += 1
            while i < len(lines):
                s = join(lines[i])
                if any(s.startswith(h) for h in HEADS) or s.startswith("NATIONAL POISON"):
                    break
                for w in lines[i]:
                    k = max([j for j, c in enumerate(cols) if w[0] >= c[0] - 3] or [0])
                    vals[k] = (vals[k] + " " + w[4]).strip()
                i += 1
            for c, v in zip(cols, vals):
                prod[c[1].replace("ApplicationMethod", "Application Method")] = v
        found.append(prod)
    return found


def clock(t):
    return datetime.datetime.strptime(t, "%I:%M %p").strftime("%H:%M")


def write_csv(name, rows, cols=None):
    with open(os.path.join(HERE, name), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols or list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def main():
    files = sorted(glob.glob(os.path.join(sys.argv[1], "Orkin Service Report *.pdf")))
    reports, apps, staged = [], [], []
    for path in files:
        number = re.search(r"(\d+)\.pdf$", path).group(1)
        text = subprocess.run(["pdftotext", "-layout", path, "-"], capture_output=True, text=True, check=True).stdout
        if "SERVICE ADDRESS" in text:
            block = re.search(r"SERVICE ADDRESS(.*?)BILLING ADDRESS", text, re.S).group(1)
            width = len(text.split("SERVICE INFORMATION")[0].split("\n")[-1]) - 2
            addr = " ".join(l[:width].strip() for l in block.splitlines())
            date = re.search(r"Date of Service\s+(\S+)", text).group(1)
        else:
            addr = re.search(r"^\s+Address\s+(.*)", text, re.M).group(1)
            date = re.search(r"Service Date\s+(\S+)", text).group(1)
        hits = [(n, c) for pat, n, c in FACILITIES if re.search(pat, addr)]
        assert len(hits) == 1, number
        facility, city = hits[0]
        day = datetime.datetime.strptime(date, "%m/%d/%Y").date().isoformat()
        t_in = clock(re.search(r"Time In\s+(\d+:\d+ [AP]M)", text).group(1))
        t_out = clock(re.search(r"Time Out\s+(\d+:\d+ [AP]M)", text).group(1))
        service = re.search(r"Service Type\s+(.*)", text).group(1).strip()
        charge = re.search(r"Today's Service\s+\$\s*([\d,.]+)", text).group(1)
        prods = products(path)
        assert prods, number
        reports.append({"service_report": number, "service_date": day, "facility": facility, "city": city,
                        "service_type": service, "time_in": t_in, "time_out": t_out,
                        "service_charge_usd": charge, "product_lines": len(prods),
                        "sha256": hashlib.sha256(open(path, "rb").read()).hexdigest()})
        plist = []
        for n, p in enumerate(prods, 1):
            qty, unit = p["Quantity"].split(" ", 1)
            ai, pct = p["Active Ingredient"].rsplit(", ", 1)
            diluted = "dilution" in p["Application Rate"]
            row = {"service_report": number, "line": n, "service_date": day, "facility": facility,
                   "product": p["Product Name"], "epa_reg_no": p["EPA #"], "active_ingredient": ai.title(),
                   "active_ingredient_pct": pct.rstrip("%"), "formulation": p["Formulation"],
                   "quantity_as_written": qty, "unit": UNITS[unit],
                   "quantity_basis": "diluted spray mix" if diluted else "product",
                   "amount_in_totals": "no" if diluted else "yes",
                   "application_rate": p["Application Rate"], "application_method": p["Application Method"],
                   "equipment": p["Application Equipment"], "target_pests": p["Target Pests"],
                   "treated_areas": p["Location"]}
            apps.append(row)
            plist.append({k: v for k, v in row.items() if k not in ("service_report", "service_date", "facility", "line")})
        chem = "; ".join(f"{a['product']} ({a['active_ingredient']}) {a['quantity_as_written']} {a['unit']}"
                         + (" diluted mix [not used in totals]" if a["amount_in_totals"] == "no" else "")
                         for a in plist)
        props = {"application_date": day, "time_in": t_in, "time_out": t_out, "facility": facility, "city": city,
                 "contractor": "Orkin", "service_report": number, "service_type": service,
                 "record_type": "structural pest control service report", "products": plist,
                 "loc_quality": "parish facility name only; not geocoded", "confidence": "high"}
        staged.append({"state_abbr": "LA", "source_key": SOURCE_KEY, "record_id": f"sttammany_orkin_{number}",
                       "year": day[:4], "county": "St. Tammany Parish", "operator": "St. Tammany Parish Government",
                       "activity": "Structural pest control at a parish facility (contractor service report; not geolocated)",
                       "chemical": chem, "helicopter": "false", "acres": "", "lat": "", "lon": "",
                       "raw_props": json.dumps(props, sort_keys=True)})
    key = lambda r: (r["service_date"], r["service_report"])
    reports.sort(key=key)
    apps.sort(key=key)
    staged.sort(key=lambda r: (json.loads(r["raw_props"])["application_date"], r["record_id"]))
    visits = collections.Counter((r["facility"], r["service_date"]) for r in reports)
    write_csv("st-tammany-la-service-reports.csv", reports)
    write_csv("st-tammany-la-applications.csv", apps)
    write_csv("st-tammany-la-staged-rows.csv", staged, STAGE_COLS)
    summary = {"tracker_id": "la-st-tammany-parish-herbicide", "service_reports": len(reports),
               "product_lines": len(apps),
               "product_lines_by_product": dict(collections.Counter(a["product"] for a in apps).most_common()),
               "reports_by_facility": dict(collections.Counter(r["facility"] for r in reports).most_common()),
               "date_min": reports[0]["service_date"], "date_max": reports[-1]["service_date"],
               "same_facility_same_day_reports": sum(v - 1 for v in visits.values()),
               "service_charges_usd": f"{sum(float(r['service_charge_usd']) for r in reports):.2f}",
               "staging_source_id": 181, "staging_source_key": SOURCE_KEY, "loaded_to_staging": True, "staged_rows": len(staged), "mapped_rows": 0}
    with open(os.path.join(HERE, "normalize_summary.json"), "w") as fh:
        json.dump(summary, fh, indent=2)
        fh.write("\n")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
