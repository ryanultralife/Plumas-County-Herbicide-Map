#!/usr/bin/env python3
"""Write the SQL that stages this batch from the CSVs in this folder.

Applications: inserts only missing app_id values for cpra-metrolink. It never
updates an existing application row and does not refresh aggregates. This
batch's former staging.pending_applications copies are removed and its private
staging.contractor_use records are linked to the inserted rows.

Staging: replaces this request's own rows in staging.spray_log_detail,
staging.planned_use and staging.contract_costs. None feed application totals.

Usage: python3 load_records.py > load.sql
"""
import csv, json, sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
REQUEST = "metrolink-row-herbicide"
BATCH = "metrolink-2026-12-29"
PULLED = "2026-12-29"
SOURCE = "cpra-metrolink"
COLS = ("app_id", "source", "region", "date", "year", "lat", "lon", "county", "land_type", "owner",
        "product", "active_ingredient", "amount", "unit", "method", "activity", "project", "status",
        "acres", "loc_quality")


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


def applications():
    rows, links = [], []
    for r in read("metrolink-2026-inserted-rows.csv"):
        assert r["source"] == SOURCE and r["year"] == "2026" and r["county"]
        assert r["loc_quality"] == "unmapped-countywide" and not r["lat"] and not r["lon"]
        row = {c: r[c] for c in COLS}
        row["year"] = int(row["year"])
        row["amount"] = float(row["amount"]) if row["amount"] else None
        row["pulled"] = PULLED
        rows.append(row)
        links.append(f"({lit('metrolink:qsi:2026-pre:' + r['source_row'])}, {lit(r['app_id'])}, {lit(r['county'])})")
    link = ("update staging.contractor_use c set app_id = v.app_id, county = v.county, match_basis = 'inserted_line'\n"
            "from (values\n" + ",\n".join(links) + "\n) as v(record_id, app_id, county)\n"
            f"where c.record_id = v.record_id and c.batch = {lit(BATCH)}\n"
            "and c.match_basis in ('unlinked_pending_after_repair', 'inserted_line');\n")
    return insert("public.applications", rows, "\non conflict (app_id) do nothing") + link


def spray_logs():
    seg = defaultdict(list)
    for r in read("metrolink-2026-inserted-rows.csv"):
        seg[r["segment"]].append(r["app_id"])
    rows = []
    for r in read("metrolink-spray-logs-2022-2026.csv"):
        mp = f"MP {r['start_mp']}-{r['end_mp']}" if r["start_mp"] or r["end_mp"] else ""
        area = "; ".join(x for x in (r["location_or_track"], mp, f"{r['acres']} acres", r["spray_type"],
                                     r["work_directive"]) if x)
        s = r["product_segment"]
        rows.append(dict(
            detail_id=r["log_id"], request_id=REQUEST, county=r["county"], operator="Quality Sprayers, Inc.",
            month=r["date"][:7], date_kind="single_date", start_date=r["date"],
            location_kind="rail_subdivision_milepost", park=f"{r['subdivision']} Subdivision", area=area,
            product="spray mix (product not recorded per load)" if not s else
                    "spray mix (Roundup Pro Concentrate, Esplanade 200 SC, Oust XP, LI 700)",
            amount=float(r["mix_gallons"]), unit="GAL_MIX",
            parse_status="adjusted: " + r["note"] if r["note"] else "clear", extraction="spreadsheet",
            source_refs=f"{r['source_file']} [{r['source_sheet']}] row {r['source_row']}",
            link_status="linked" if s else "no_product_quantities",
            operator_month_keys=[f"{REQUEST}:{s}"] if s else [],
            product_match="segment_mix" if s else None, monthly_app_ids=seg[s] if s else [],
            coverage=r["campaign"],
            label="Metrolink spray log detail in gallons of spray mix; not an additional application"))
    return insert("staging.spray_log_detail", rows)


def planned():
    rows = []
    for r in read("metrolink-contract-scope.csv"):
        details = {k: r[k] for k in ("agency", "subcontractor", "contract_document", "awarded", "executed",
                                     "base_term_end", "option_term_end", "scope")}
        rows.append(dict(record_id=r["record_id"], category="contract_scope", request_id=REQUEST,
                         county=r["county"], operator=r["contractor"], plan_kind="rail_right_of_way_vegetation_control",
                         doc_id="MS289-22", source_ref="Metrolink public records release 2026-12-29",
                         name="Metrolink system right-of-way vegetation control", location_method=r["location_method"],
                         planned_chemicals=None, chemicals_basis="not_stated", details=details,
                         application_status=r["application_status"]))
    return insert("staging.planned_use", rows)


def costs():
    rows = read("contract-costs.csv")
    for r in rows:
        r["amount_usd"] = float(r["amount_usd"])
    return insert("staging.contract_costs", rows)


def main():
    parts = ["begin;\n", f"delete from staging.pending_applications where batch = {lit(BATCH)};\n"]
    for t in ("spray_log_detail", "planned_use", "contract_costs"):
        parts.append(f"delete from staging.{t} where request_id = {lit(REQUEST)};\n")
    parts += [applications(), spray_logs(), planned(), costs(), "commit;\n"]
    sys.stdout.write("".join(parts))


if __name__ == "__main__":
    main()
