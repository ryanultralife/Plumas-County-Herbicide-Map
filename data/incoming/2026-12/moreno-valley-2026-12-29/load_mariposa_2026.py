#!/usr/bin/env python3
"""Write the SQL that loads the 2026 Mariposa Landscapes rows.

Inserts only missing app_id values for cpra-moreno-valley-mariposa and links
each matching staging.contractor_use record to its new app_id. It never updates
an existing application row and does not refresh aggregates.

Usage: python3 load_mariposa_2026.py > load_mariposa.sql
"""
import sys
from load_records import PULLED, insert, lit, read

SOURCE = "cpra-moreno-valley-mariposa"


def main():
    rows, links = [], []
    for r in read("mariposa-2026-inserted-rows.csv"):
        assert r["source"] == SOURCE and r["loc_quality"] == "unmapped-countywide" and r["year"] == "2026"
        row = {c: r[c] for c in ("app_id", "source", "region", "date", "year", "lat", "lon", "county",
                                 "land_type", "owner", "product", "active_ingredient", "amount", "unit",
                                 "method", "activity", "project", "status", "acres", "loc_quality")}
        row["year"] = int(row["year"])
        row["amount"] = float(row["amount"])
        row["pulled"] = PULLED
        rows.append(row)
        links.append(f"({lit(r['contractor_use_record_id'])}, {lit(r['app_id'])})")
    link = ("update staging.contractor_use c set app_id = v.app_id, match_basis = 'inserted_line'\n"
            "from (values\n" + ",\n".join(links) + "\n) as v(record_id, app_id)\n"
            "where c.record_id = v.record_id and c.batch = 'moreno-valley-2026-12-29'\n"
            "and c.match_basis in ('unlinked_2026_pur_not_available', 'inserted_line');\n")
    sys.stdout.write("begin;\n" + insert("public.applications", rows, "\non conflict (app_id) do nothing")
                     + link + "commit;\n")


if __name__ == "__main__":
    main()
