#!/usr/bin/env python3
"""Write the SQL that loads this batch from the CSVs in this folder.

Applications: inserts only missing app_id values for cpra-redding-parks. It
never updates an existing application row and does not refresh aggregates.

Extras: replaces this batch's own rows in the private staging tables for
planned use, policies, costs, work orders and spray-log location detail.
None of those feed application totals.

Usage: python3 load_records.py > load.sql
"""
import csv, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REQUESTS = ("city-of-redding-pca", "city-of-merced-pca")
PULLED = "2026-12-29"


def read(name):
    with (HERE / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def lit(v):
    if v is None or v == "":
        return "null"
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return repr(v)
    if isinstance(v, list):
        return "array[" + ", ".join(lit(x) for x in v) + "]::text[]"
    if isinstance(v, dict):
        return lit(json.dumps(v, ensure_ascii=False)) + "::jsonb"
    return "'" + str(v).replace("'", "''") + "'"


def split(s):
    return [x for x in s.split("; ") if x]


def insert(table, rows, conflict=""):
    cols = list(rows[0])
    vals = ",\n".join("(" + ", ".join(lit(r[c]) for c in cols) + ")" for r in rows)
    return f"insert into {table} ({', '.join(cols)}) values\n{vals}{conflict};\n"


def applications():
    rows = []
    for r in read("redding-parks-inserted-rows.csv"):
        assert r["source"] == "cpra-redding-parks" and r["loc_quality"] == "unmapped-countywide"
        row = {c: r[c] for c in ("app_id", "source", "region", "date", "year", "lat", "lon", "county",
                                 "land_type", "owner", "product", "active_ingredient", "amount", "unit",
                                 "method", "activity", "project", "status", "acres", "loc_quality")}
        row["year"] = int(row["year"])
        row["amount"] = float(row["amount"]) if row["amount"] else None
        row["pulled"] = PULLED
        rows.append(row)
    return insert("public.applications", rows, "\non conflict (app_id) do nothing")


def planned():
    rows = []
    for r in read("redding-pca-recommendations.csv"):
        details = {k: r[k] for k in ("expiration_date", "proposed_area", "note") if r[k]}
        details["rates"] = split(r["rates"])
        if r["reg_nos"]:
            details["reg_nos"] = split(r["reg_nos"])
        rows.append(dict(record_id=r["record_id"], category="pca_recommendation", request_id=r["request_id"],
                         notification_year=int(r["recommendation_year"]), notice_date=r["recommendation_date"],
                         county=r["county"], operator=r["operator"], plan_kind=r["plan_kind"], doc_id=r["doc_id"],
                         source_ref=r["source_ref"], name=r["site"], location_method=r["location_method"],
                         planned_chemicals=split(r["planned_chemicals"]), chemicals_basis=r["chemicals_basis"],
                         details=details, application_status=r["application_status"]))
    for r in read("merced-contract-scope.csv"):
        details = {k: r[k] for k in ("agency", "street", "contract_executed", "contract_term_end", "record_type") if r[k]}
        rows.append(dict(record_id=r["segment_id"], category="contract_scope", request_id=r["request_id"],
                         notification_year=None, notice_date=None, county=r["county"],
                         operator=r["contractor"], plan_kind=r["scope_type"], doc_id="", source_ref="PRR-2026-1043",
                         name=r["location_name"], location_method=r["location_method"], planned_chemicals=None,
                         chemicals_basis="not_stated", details=details, application_status=r["application_status"]))
    return insert("staging.planned_use", rows)


def policies():
    rows = read("ipm-policies.csv")
    for r in rows:
        r["alternatives"] = split(r["alternatives"])
    return insert("staging.ipm_policies", rows)


def costs():
    rows = read("contract-costs.csv")
    for r in rows:
        r["amount_usd"] = float(r["amount_usd"])
    return insert("staging.contract_costs", rows)


def work_orders():
    rows = read("merced-work-orders.csv")
    for r in rows:
        r["year"] = int(r["year"])
        r["reported_mix_gallons"] = float(r["reported_mix_gallons"]) if r["reported_mix_gallons"] else None
    return insert("staging.city_work_orders", rows)


def spray_logs():
    rows = read("spray-log-pilot-detail.csv")
    for r in rows:
        r["amount"] = float(r["amount"])
        r["operator_month_keys"] = split(r["operator_month_keys"])
        r["monthly_app_ids"] = split(r["monthly_app_ids"])
    links = [dict(operator_month_key=r["operator_month_key"], app_id=r["app_id"], request_id="city-of-redding-pca",
                  county="Shasta", operator_id="4500005", month=r["operator_month_key"].split(":")[1],
                  product=r["product"]) for r in read("spray-log-month-applications.csv")]
    return insert("staging.spray_log_detail", rows) + insert("staging.operator_month_links", links)


def main():
    ids = ", ".join(lit(x) for x in REQUESTS)
    parts = ["begin;\n", (HERE / "extras.sql").read_text(), "\n"]
    for t in ("planned_use", "ipm_policies", "contract_costs", "city_work_orders", "spray_log_detail", "operator_month_links"):
        parts.append(f"delete from staging.{t} where request_id in ({ids});\n")
    parts += [applications(), planned(), policies(), costs(), work_orders(), spray_logs(), "commit;\n"]
    sys.stdout.write("".join(parts))


if __name__ == "__main__":
    main()
