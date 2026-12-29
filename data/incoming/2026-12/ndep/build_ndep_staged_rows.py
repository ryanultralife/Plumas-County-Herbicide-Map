#!/usr/bin/env python3
"""Build the NDEP staged-row file from the committed transcriptions.

Usage, from this folder:
  python3 build_ndep_staged_rows.py

Reads ndep-annual-use.csv and ndep-pgp91-treatment-logs.csv.
Writes ndep-staged-rows.csv, one row per staging record, and
ndep-log-reconciliation.csv, one row per PGP-91 annual product line.

Each dated PGP-91 log row is one application. Where the log rows cover an
annual product line, that line is dropped from the annual summary. Where the
log covers only part of a line, the remainder stays in the summary. Lines the
log does not cover stay in the summary as printed. No amount is counted twice.

Applicator names and location text are not in the inputs and are not written.
"""
import csv
import json
import os
from collections import OrderedDict, defaultdict
from decimal import Decimal

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE_KEY = "nv_ndep_pgp_annual_use_summaries"

PRODUCT_ALIASES = {
    "Altosid P-35": "Altosid P35",
    "MetaLarv S-PT": "Metalarv S-PT",
    "Metalarv": "Metalarv S-PT",
    "Anvil 2 + 2 ULV": "Anvil 2+2 ULV",
}
ADULTICIDE = {"Anvil 2+2 ULV", "Pyronyl 525", "Zenivex E20"}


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



def unit_class(unit):
    u = unit.lower().strip(".")
    if u in ("lbs", "lb", "pounds", "pound"):
        return "lbs"
    if u in ("gallons", "gal"):
        return "gallons"
    if u == "fl oz":
        return "fl oz"
    return "count"


def fmt(d):
    s = format(d.normalize(), "f")
    return s


def rounding_step(text):
    """Half of the last printed digit, so a rounded annual figure is not a remainder."""
    exp = Decimal(text.replace(",", "")).as_tuple().exponent
    return Decimal(5).scaleb(exp - 1)


def reconcile(annual, log):
    sums = defaultdict(Decimal)
    for r in log:
        if r["amount_in_totals"] == "yes":
            key = (r["reporting_year"], r["product"], r["application_method"], unit_class(r["unit_as_written"]))
            sums[key] += Decimal(r["amount_as_written"])
    years = {r["reporting_year"] for r in log}
    kept, report = [], []
    for row in annual:
        if row["permit_number"] != "PGP-91" or row["reporting_year"] not in years:
            kept.append(row)
            continue
        product = PRODUCT_ALIASES.get(row["product"], row["product"])
        key = (row["reporting_year"], product, row["application_method"], unit_class(row["unit_as_written"]))
        annual_amt = Decimal(row["amount_as_written"].replace(",", ""))
        logged = sums.get(key, Decimal(0))
        rest = annual_amt - logged
        if row["amount_in_totals"] == "no":
            status, rest = "suspect annual line, kept out of totals", annual_amt
        elif logged == 0:
            status = "not covered by usable log amounts, kept in summary"
        elif rest <= 0 or rest <= annual_amt * Decimal("0.01") or rest <= rounding_step(row["amount_as_written"]):
            status, rest = "replaced by log rows", Decimal(0)
        else:
            status = "partly covered by log rows, remainder kept in summary"
        report.append({
            "annual_record_id": row["record_id"], "reporting_year": row["reporting_year"],
            "product": row["product"], "application_method": row["application_method"],
            "annual_amount": row["amount_as_written"], "unit": row["unit_as_written"],
            "log_amount": fmt(logged), "summary_amount": fmt(rest), "status": status,
        })
        if rest > 0:
            line = dict(row)
            if logged > 0 and row["amount_in_totals"] != "no":
                line["amount_as_written"] = fmt(rest)
                line["_remainder"] = True
            kept.append(line)
    return kept, report


def main():
    annual = list(csv.DictReader(open(os.path.join(HERE, "ndep-annual-use.csv"))))
    log = list(csv.DictReader(open(os.path.join(HERE, "ndep-pgp91-treatment-logs.csv"))))
    kept, report = reconcile(annual, log)
    groups = OrderedDict()
    for row in kept:
        groups.setdefault(summary_id(row), []).append(row)
    log_years = {r["reporting_year"] for r in log}

    out = []
    for sid, lines in groups.items():
        first = lines[0]
        acres = ""
        for line in lines:
            if line.get("group_acres_as_written") and line.get("acres_in_totals") == "yes" and "season" in line.get("group_acres_label", "").lower():
                acres = line["group_acres_as_written"].replace(",", "")
                break
        reduced = first["permit_number"] == "PGP-91" and first["reporting_year"] in log_years
        props = {
            "document": f"{first['document']}, page {first['page']}",
            "record_type": "annual use summary, not a dated application",
            "state": first.get("state") or "NV",
            "product_lines": len(lines),
            "counts_toward_totals": "summary",
        }
        if reduced:
            props["record_type"] = "annual use not covered by the dated treatment log"
        parts = []
        for x in lines:
            t = product_text(x)
            if x.get("_remainder"):
                t += " [remainder after dated log rows]"
            parts.append(t)
        label = "Annual pesticide use not in the dated treatment log" if reduced else "Annual pesticide use summary"
        out.append({
            "state_abbr": first.get("state") or "NV",
            "source_key": SOURCE_KEY,
            "record_id": sid,
            "year": first["reporting_year"],
            "county": county_for(sid),
            "operator": operator_for(sid, first["permittee"]),
            "activity": f"{label}, {first['document']}, {first['permit_number']}",
            "chemical": "; ".join(parts),
            "helicopter": "false",
            "acres": acres,
            "lat": "",
            "lon": "",
            "raw_props": json.dumps(props, sort_keys=True),
        })

    for row in log:
        year = int(row["reporting_year"])
        operator = ("Northern Nevada Public Health" if year >= 2023 else "Washoe County Health District") + " Vector-Borne Diseases Program"
        mapped = row["coordinate_status"] != "suspect, not mapped"
        amount_ok = row["amount_in_totals"] == "yes"
        props = {
            "application_date": row["application_date"],
            "log_record_no": row["log_record_no"],
            "document": f"{row['document']}, pages {row['page']}",
            "record_type": "dated treatment log application",
            "counts_toward_totals": "yes",
            "epa_reg_no": row["epa_reg_no"],
            "application_method": row["application_method"],
            "amount_as_written": row["amount_as_written"],
            "unit_as_written": row["unit_as_written"],
            "amount_in_totals": row["amount_in_totals"],
            "acres_as_written": row["acres_as_written"],
            "acres_in_totals": row["acres_in_totals"],
            "coordinate_status": row["coordinate_status"],
        }
        if row["water_type"]:
            props["water_type"] = row["water_type"]
        if row["note"]:
            props["note"] = row["note"]
        if not mapped:
            props["lat_as_printed"] = row["lat"]
            props["lon_as_printed"] = row["lon"]
        kind = "adulticide" if row["product"] in ADULTICIDE else "larvicide"
        chemical = row["product"]
        if amount_ok:
            chemical += f" {row['amount_as_written']} {row['unit_as_written']}"
        out.append({
            "state_abbr": "NV",
            "source_key": SOURCE_KEY,
            "record_id": row["record_id"],
            "year": row["reporting_year"],
            "county": row["county"],
            "operator": operator,
            "activity": f"Mosquito {kind} application, {row['application_date']}, {row['application_method']}",
            "chemical": chemical,
            "helicopter": "true" if row["application_method"] == "Rotary Aircraft" else "false",
            "acres": fmt(Decimal(row["acres_as_written"])) if row["acres_in_totals"] == "yes" else "",
            "lat": row["lat"] if mapped else "",
            "lon": row["lon"] if mapped else "",
            "raw_props": json.dumps(props, sort_keys=True),
        })

    fields = ["state_abbr", "source_key", "record_id", "year", "county", "operator", "activity", "chemical", "helicopter", "acres", "lat", "lon", "raw_props"]
    with open(os.path.join(HERE, "ndep-staged-rows.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    with open(os.path.join(HERE, "ndep-log-reconciliation.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(report[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(report)
    print(f"wrote {len(out)} staged rows ({len(groups)} annual summaries, {len(log)} log rows)")


if __name__ == "__main__":
    main()
