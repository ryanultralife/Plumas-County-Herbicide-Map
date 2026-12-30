#!/usr/bin/env python3
"""Write the SQL that loads this batch from the CSVs in this folder.

Replaces these requests' own rows in the private staging tables for spray-log
detail, planned use and costs. It does not touch public.applications or any
aggregate. The tables are defined in ../extra-records-2026-12-28/extra_records.sql,
../planned-use-2026-12-28/planned_use.sql and ../merced-redding-2026-12-29/extras.sql.

Usage: python3 load_records.py > load.sql
"""
import csv, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BURBANK = "city-of-burbank-pca"
CATHEDRAL = "city-of-cathedral-city-pca"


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


def split(s):
    return [x for x in s.split("; ") if x]


def insert(table, rows):
    cols = list(rows[0])
    vals = ",\n".join("(" + ", ".join(lit(r[c]) for c in cols) + ")" for r in rows)
    return f"insert into {table} ({', '.join(cols)}) values\n{vals};\n"


def spray_logs():
    rows = read("burbank-spray-log-detail.csv")
    for r in rows:
        r["amount"] = float(r["amount"])
        r["operator_month_keys"] = split(r["operator_month_keys"])
        r["monthly_app_ids"] = split(r["monthly_app_ids"])
    links = [dict(operator_month_key=f"{BURBANK}:{r['month']}", app_id=r["pur_app_id"], request_id=BURBANK,
                  county="Los Angeles", operator_id="192010A", month=r["month"], product=r["product"])
             for r in read("burbank-monthly-reports.csv") if r["pur_app_id"]]
    return insert("staging.spray_log_detail", rows) + insert("staging.operator_month_links", links)


def planned():
    rows = []
    for r in read("cathedral-city-contract-scope.csv"):
        details = {k: r[k] for k in ("agency", "street", "service", "frequency", "contract_executed",
                                     "contract_term_end", "contract_document", "record_type") if r[k]}
        details["contract_term_end_basis"] = "9 months from the effective date"
        rows.append(dict(record_id=r["segment_id"], category="contract_scope", request_id=r["request_id"],
                         county=r["county"], operator=r["contractor"], plan_kind=r["scope_type"],
                         source_ref="PRA #26-934", name=r["location_name"], location_method=r["location_method"],
                         planned_chemicals=None, chemicals_basis="not_stated", details=details,
                         application_status=r["application_status"]))
    return insert("staging.planned_use", rows)


def costs():
    rows = read("contract-costs.csv")
    for r in rows:
        r["amount_usd"] = float(r["amount_usd"])
    return insert("staging.contract_costs", rows)


def main():
    parts = ["begin;\n"]
    for t, req in (("spray_log_detail", BURBANK), ("operator_month_links", BURBANK),
                   ("planned_use", CATHEDRAL), ("contract_costs", CATHEDRAL)):
        parts.append(f"delete from staging.{t} where request_id = {lit(req)};\n")
    parts += [spray_logs(), planned(), costs(), "commit;\n"]
    sys.stdout.write("".join(parts))


if __name__ == "__main__":
    main()
