#!/usr/bin/env python3
"""Normalize the Hancock County, IA 2026 Weed Commissioner's Report.

Usage: python3 normalize_hancock_ia.py "2026 County WC Annual Report.pdf"
Reads the filled PDF form fields. Needs PyMuPDF.
"""
import csv
import hashlib
import json
import os
import sys

import pymupdf

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE_KEY = "ia_hancock_county_weed_commissioner_annual_2026"
STAGE_COLS = ["state_abbr", "source_key", "record_id", "year", "county", "operator", "activity",
              "chemical", "helicopter", "acres", "lat", "lon", "raw_props"]
HOLD = {
    "Terraview": "TerraVue is a dry granule, so a quantity in gallons is not a usable product amount",
    "MSM 60": "MSM 60 is a dry product, so a quantity in gallons is not a usable product amount",
    "Premier 90": "Premier 90 is a nonionic surfactant, not a herbicide",
}


def write_csv(name, rows, cols=None):
    with open(os.path.join(HERE, name), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols or list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def main():
    path = sys.argv[1]
    sha = hashlib.sha256(open(path, "rb").read()).hexdigest()
    fields = {}
    for page in pymupdf.open(path):
        for w in page.widgets():
            v = (w.field_value or "").strip()
            if v and v != "Off":
                fields[w.field_name] = v
    lines = []
    i = 1
    while f"Example MilestoneRow{i}" in fields:
        name = fields[f"Example MilestoneRow{i}"]
        qty = fields[f"332 gallonsRow{i}"]
        amount, unit = qty.split(" ", 1)
        flag = HOLD.get(name, "")
        lines.append({"line": i, "product_as_written": name, "rate_as_written": fields[f"4 fluid ounces per acreRow{i}"],
                      "quantity_as_written": amount, "unit_as_written": unit,
                      "to_control": fields[f"Thistle and teasel on roadsideRow{i}"],
                      "amount_in_totals": "no" if flag else "yes", "flag": flag})
        i += 1
    assert fields.get("Check Box5") == "Yes"
    program = [
        {"item": "contract spraying used in 2026", "value": "yes", "unit": ""},
        {"item": "share of spray program contracted", "value": fields["If yes what percentage of your total spray program is contracted"], "unit": "percent"},
        {"item": "contract rate", "value": fields["mile"], "unit": "USD per mile"},
        {"item": "total contract cost", "value": fields["undefined"].replace(",", ""), "unit": "USD"},
        {"item": "county spending on herbicide purchases", "value": fields["undefined_2"].replace(",", ""), "unit": "USD"},
    ]
    chem = []
    for l in lines:
        t = f"{l['product_as_written']} {l['quantity_as_written']} {l['unit_as_written']}"
        if l["amount_in_totals"] == "no":
            t += " [as written; not used in totals]"
        chem.append(t)
    props = {"record_type": "annual usage summary, not a dated application", "counts_toward_totals": "summary",
             "reporting_year": 2026, "source_file": os.path.basename(path), "page": 4,
             "products": lines, "loc_quality": "county-level summary; not geocoded", "confidence": "medium"}
    staged = [{"state_abbr": "IA", "source_key": SOURCE_KEY, "record_id": "hancockia_wc_2026", "year": 2026,
               "county": "Hancock", "operator": "Hancock County (IA)",
               "activity": "County weed control annual herbicide usage summary, 2026 Weed Commissioner's Report",
               "chemical": "; ".join(chem), "helicopter": "false", "acres": "", "lat": "", "lon": "",
               "raw_props": json.dumps(props, sort_keys=True)}]
    write_csv("hancock-ia-annual-use.csv", lines)
    write_csv("hancock-ia-program-reference.csv", program)
    write_csv("hancock-ia-staged-rows.csv", staged, STAGE_COLS)
    summary = {"tracker_id": "ia-hancock-county-roadside-herbicide", "input_sha256": sha, "pages": 5,
               "product_lines": len(lines), "product_lines_in_totals": sum(l["amount_in_totals"] == "yes" for l in lines),
               "staging_source_id": 180, "staging_source_key": SOURCE_KEY, "loaded_to_staging": True, "staged_rows": 1, "mapped_rows": 0}
    with open(os.path.join(HERE, "normalize_summary.json"), "w") as fh:
        json.dump(summary, fh, indent=2)
        fh.write("\n")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
