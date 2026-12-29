#!/usr/bin/env python3
"""Build the NDEP staged-row file from the committed transcriptions.

Usage, from this folder:
  python3 build_ndep_staged_rows.py

Reads ndep-annual-use.csv and ndep-pgp91-2024-treatment-log.csv.
Writes ndep-staged-rows.csv, one row per staging record.

Annual summaries are one unmapped row per permit and reporting year.
The 2024 PGP-91 Appendix B log is written as dated rows with the printed
coordinates. Those log rows do not replace the 2024 annual summary, because
the log does not list the briquet tablet lines. They are marked
counts_toward_totals=no so the log and the summary are not both counted.

Applicator names and location text are not in the inputs and are not written.
"""
import csv
import json
import os
from collections import OrderedDict

HERE = os.path.dirname(os.path.abspath(__file__))




def operator_for(sid, permittee):
    if sid.startswith(("ndep_pgp82_", "ndep_pgp81_", "ndep_pgp83_", "ndep_pgp75_")):
        return "Humboldt-Toiyabe National Forest"
    return permittee

def county_for(sid):
    if sid.startswith("ndep_pgp82_"):
        return "Carson and Bridgeport Ranger Districts"
    if sid.startswith("ndep_pgp81_"):
        return "Austin/Tonopah and Ely Ranger Districts"
    if sid.startswith("ndep_pgp83_"):
        return "Spring Mountain NRA"
    if sid.startswith("ndep_pgp75_"):
        return "Mt City, Jarbidge, Ruby and Santa Rosa Ranger Districts"
    if sid.startswith("ndep_pgp93_"):
        return "Douglas"
    if sid.startswith("ndep_pgp91_"):
        return "Washoe"
    return ""

def summary_id(row):
    permit = row["permit_number"].lower().replace("-", "")
    year = row["reporting_year"]
    if row["record_id"].startswith("ndep_dcmad_"):
        return f"ndep_pgp93_{year}"
    return f"ndep_{permit}_{year}"


def product_text(row):
    unit = row["unit_as_written"]
    amount = row["amount_as_written"]
    method = row["application_method"]
    bits = [row["product"], amount]
    if unit:
        bits.append(unit)
    elif row["amount_basis"] and "ai" in row["amount_basis"].lower():
        bits.insert(1, "AI")
    text = " ".join(b for b in bits if b)
    if method:
        text += f" ({method})"
    if row.get("amount_in_totals") == "no":
        text += " [as written; not used in totals]"
    if row.get("acres_as_written"):
        text += f" / {row['acres_as_written']} ac"
        if row.get("acres_in_totals") == "no":
            text += " [acres as written; not used in totals]"
    if row.get("group_acres_as_written"):
        text += f" / group acres {row['group_acres_as_written']} ({row['group_acres_label']})"
        if row.get("acres_in_totals") == "no":
            text += " [as written; not used in totals]"
    return text


def main():
    annual = list(csv.DictReader(open(os.path.join(HERE, "ndep-annual-use.csv"))))
    log = list(csv.DictReader(open(os.path.join(HERE, "ndep-pgp91-2024-treatment-log.csv"))))
    groups = OrderedDict()
    for row in annual:
        groups.setdefault(summary_id(row), []).append(row)

    out = []
    for sid, lines in groups.items():
        first = lines[0]
        acres = ""
        for line in lines:
            if line.get("group_acres_as_written") and line.get("acres_in_totals") == "yes" and "season" in line.get("group_acres_label", "").lower():
                acres = line["group_acres_as_written"].replace(",", "")
                break
            if line.get("acres_as_written") and line.get("acres_in_totals") == "yes" and not line.get("group_acres_label"):
                # product-level acres are not a summary acreage
                pass
        props = {
            "document": f"{first['document']}, page {first['page']}",
            "record_type": "annual use summary, not a dated application",
            "state": first.get("state") or "NV",
            "product_lines": len(lines),
            "counts_toward_totals": "summary",
        }
        out.append({
            "state_abbr": first.get("state") or "NV",
            "source_key": "nv_ndep_pgp_annual_use_summaries",
            "record_id": sid,
            "year": first["reporting_year"],
            "county": county_for(sid),
            "operator": operator_for(sid, first["permittee"]),
            "activity": f"Annual pesticide use summary, {first['document']}, {first['permit_number']}",
            "chemical": "; ".join(product_text(x) for x in lines),
            "acres": acres,
            "lat": "",
            "lon": "",
            "raw_props": json.dumps(props, sort_keys=True),
        })

    for row in log:
        props = {
            "application_date": row["application_date"],
            "log_record_no": row["log_record_no"],
            "document": f"{row['document']}, pages {row['page']}",
            "record_type": "dated treatment log detail",
            "counts_toward_totals": "no",
            "counting_note": "Detail of the 2024 annual summary. The summary stays the counted total because the log does not list the briquet tablet lines.",
            "amount_as_written": row["amount_as_written"],
            "unit_as_written": row["unit_as_written"],
            "acres_as_written": row["acres_as_written"],
        }
        out.append({
            "state_abbr": "NV",
            "source_key": "nv_ndep_pgp_annual_use_summaries",
            "record_id": row["record_id"],
            "year": row["reporting_year"],
            "county": "Washoe",
            "operator": "Northern Nevada Public Health Vector-Borne Diseases Program",
            "activity": f"Mosquito larvicide application, {row['application_date']}, {row['application_method']}",
            "chemical": f"{row['product']} {row['amount_as_written']} {row['unit_as_written']}",
            "acres": row["acres_as_written"],
            "lat": row["lat"],
            "lon": row["lon"],
            "raw_props": json.dumps(props, sort_keys=True),
        })

    path = os.path.join(HERE, "ndep-staged-rows.csv")
    fields = ["state_abbr", "source_key", "record_id", "year", "county", "operator", "activity", "chemical", "acres", "lat", "lon", "raw_props"]
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    print(f"wrote {len(out)} staged rows ({len(groups)} annual summaries, {len(log)} log rows)")


if __name__ == "__main__":
    main()
