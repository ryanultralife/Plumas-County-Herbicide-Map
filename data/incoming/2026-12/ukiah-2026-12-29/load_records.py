#!/usr/bin/env python3
"""Write the SQL that loads this batch from the CSVs in this folder.

Replaces this request's own rows in the private staging tables for planned
use, policies and costs. It does not touch public.applications or any
aggregate. The tables are defined in ../extra-records-2026-12-28/extra_records.sql
and ../planned-use-2026-12-28/planned_use.sql.

Usage: python3 load_records.py > load.sql
"""
import csv, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REQUEST = "city-of-ukiah-pca"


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


def planned():
    rows = []
    for r in read("ukiah-contract-scope.csv"):
        details = {k: r[k] for k in ("agency", "street", "service_area", "contract_executed",
                                     "contract_term_end", "contract_document", "record_type") if r[k]}
        rows.append(dict(record_id=r["segment_id"], category="contract_scope", request_id=r["request_id"],
                         county=r["county"], operator=r["contractor"], plan_kind=r["scope_type"],
                         source_ref="PRA #26-261", name=r["location_name"], location_method=r["location_method"],
                         planned_chemicals=None, chemicals_basis="not_stated", details=details,
                         application_status=r["application_status"]))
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


def main():
    parts = ["begin;\n"]
    for t in ("planned_use", "ipm_policies", "contract_costs"):
        parts.append(f"delete from staging.{t} where request_id = {lit(REQUEST)};\n")
    parts += [planned(), policies(), costs(), "commit;\n"]
    sys.stdout.write("".join(parts))


if __name__ == "__main__":
    main()
