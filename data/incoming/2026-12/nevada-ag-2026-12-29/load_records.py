#!/usr/bin/env python3
"""Write the SQL that loads this batch from the CSVs in this folder.

Applications: inserts only missing app_id values for cpra-nevada-ag-2026-12-29.
It never updates an existing application row and does not refresh aggregates.

Staging: replaces this batch's own rows in staging.pending_applications and
staging.planned_use. Neither feeds application totals. Contractor records in
staging.contractor_use are loaded privately and are not committed.

Usage: python3 load_records.py > load.sql
"""
import csv, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REQUEST = "nevada-ag-pur-2024"
BATCH = "nevada-ag-2026-12-29"
PULLED = "2026-12-29"
HOLD = "awaiting_statewide_repair"
COLS = ("app_id", "source", "region", "date", "year", "lat", "lon", "county", "land_type", "owner",
        "product", "active_ingredient", "amount", "unit", "method", "activity", "project", "status",
        "acres", "loc_quality")
NUMERIC = ("lat", "lon", "amount", "acres", "product_qty")


def read(name):
    with (HERE / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def lit(v):
    if v is None or v == "":
        return "null"
    if isinstance(v, (int, float)):
        return repr(v)
    if isinstance(v, list):
        return "array[" + ", ".join(lit(x) for x in v) + "]::text[]"
    if isinstance(v, dict):
        return lit(json.dumps(v, ensure_ascii=False)) + "::jsonb"
    return "'" + str(v).replace("'", "''") + "'"


def insert(table, rows, conflict=""):
    cols = list(rows[0])
    vals = ",\n".join("(" + ", ".join(lit(r[c]) for c in cols) + ")" for r in rows)
    return f"insert into {table} ({', '.join(cols)}) values\n{vals}{conflict};\n"


def typed(r, cols):
    row = {c: r.get(c, "") for c in cols}
    for c in cols:
        if c in NUMERIC:
            row[c] = float(row[c]) if row[c] else None
        if c == "year":
            row[c] = int(row[c]) if row[c] else None
    return row


def applications():
    rows = []
    for r in read("nevada-inserted-rows.csv"):
        assert r["source"] == "cpra-nevada-ag-2026-12-29" and r["year"] == "2026"
        assert r["loc_quality"] == "unmapped-countywide" and not r["lat"] and not r["lon"]
        row = typed(r, COLS)
        row["pulled"] = PULLED
        rows.append(row)
    return insert("public.applications", rows, "\non conflict (app_id) do nothing")


def pending():
    cols = COLS + ("reg_no", "product_qty", "product_unit", "plss", "source_status")
    meta = dict(request_id=REQUEST, batch=BATCH, hold_reason=HOLD)
    rows = []
    for r in read("nevada-pending-rows.csv"):
        rows.append({**typed(r, cols), **meta, "action": "insert",
                     "details": {"file": r["file"], "source_row": int(r["source_row"]), "filed": r["filed"]}})
    for r in read("nevada-pending-revisions.csv"):
        row = typed({"app_id": r["app_id"], "source": r["app_id"].split(":")[0], "county": "Nevada",
                     "year": r["app_id"].split(":")[1][:4], "product": r["new_product"],
                     "active_ingredient": r["new_active_ingredient"], "amount": r["new_amount"], "unit": "lbs",
                     "reg_no": r["new_reg_no"], "product_qty": r["product_qty"],
                     "product_unit": r["product_unit"], "source_status": r["new_status"]}, cols)
        rows.append({**row, **meta, "action": "replace_product",
                     "details": {"document": r["document"], "file": "nevada-pur", "source_row": int(r["source_row"]),
                                 "old_reg_no": r["old_reg_no"], "old_product": r["old_product"],
                                 "old_status": r["old_status"]}})
    return insert("staging.pending_applications", rows)


def planned():
    rows = []
    for r in read("notices-of-intent.csv"):
        details = {k: r[k] for k in ("permit", "site_number", "plss", "site_code", "site_name", "reg_no", "product",
                                     "application_rate", "reported_quantity", "reported_unit", "treated_amount",
                                     "treated_unit", "method", "target_pest", "applicator", "source_status",
                                     "review_status", "submitted_date", "in_december_17_export") if r[k]}
        details["reported_quantity_note"] = "Quantity Used repeats the rate figure; not a total quantity"
        rows.append(dict(record_id=r["record_id"], category="notice_of_intent", notice_id=r["document"],
                         request_id=r["request_id"], notification_year=int(r["planned_application_date"][:4]),
                         notice_date=r["planned_application_date"], county="Nevada", operator=r["operator"],
                         plan_kind="restricted_materials_notice_of_intent", doc_id=r["document"],
                         source_ref="C008653-121426", name=f"{r['site_name']} site {r['site_number']}",
                         lat=float(r["lat"]), lon=float(r["lon"]), location_method=r["location_method"],
                         plan_acres=float(r["treated_amount"]) if r["treated_unit"] == "ACRES" else None,
                         plan_acres_basis="notice_of_intent_treated_acres",
                         planned_chemicals=[x for x in r["active_ingredients"].split("; ") if x],
                         chemicals_basis="cdpr_product_active_ingredients", details=details,
                         application_status=r["application_status"]))
    return insert("staging.planned_use", rows)


def main():
    parts = ["begin;\n", (HERE / "staging.sql").read_text(), "\n",
             f"delete from staging.pending_applications where batch = {lit(BATCH)};\n",
             f"delete from staging.planned_use where request_id = {lit(REQUEST)} and category = 'notice_of_intent';\n",
             applications(), pending(), planned(), "commit;\n"]
    sys.stdout.write("".join(parts))


if __name__ == "__main__":
    main()
