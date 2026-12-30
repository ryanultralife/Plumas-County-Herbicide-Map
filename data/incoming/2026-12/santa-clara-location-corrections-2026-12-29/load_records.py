#!/usr/bin/env python3
"""Write the SQL that queues the Santa Clara location corrections.

Each correction is one staging.pending_applications row with action
'correct_location', keyed by the existing app_id. lat, lon and plss hold the
corrected section. This does not change public.applications or any aggregate.

Usage: python3 load_records.py > load.sql
"""
import csv, gzip, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "scraper"))
import lib

REQUEST = "scc-ag-sites"
BATCH = "santa-clara-location-corrections-2026-12-29"
HOLD = "awaiting_statewide_repair"
CONFIDENCE = {"430632U": "high", "431023R": "medium"}


def centroid(plss):
    m = re.fullmatch(r"([A-Z])(\d{2})([NS])(\d{2})([EW])(\d{2})", plss)
    lat, lon, src = lib.plss_centroid("43", *m.groups())
    if src != "cdpr":
        raise SystemExit(f"no CDPR centroid for {plss}")
    return lat, lon


def main():
    with gzip.open(HERE / "location-corrections.csv.gz", "rt", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    lines = []
    for r in rows:
        lat, lon = centroid(r["corrected_plss"])
        lines.append("\t".join([r["app_id"], r["permit"], r["site_id"], r["site_basis"], r["reported_plss"],
                                r["corrected_plss"], str(lat), str(lon), CONFIDENCE[r["permit"]]]))
    sql = ("begin;\n" + (HERE / "staging.sql").read_text() + "\n"
           f"delete from staging.pending_applications where batch = '{BATCH}';\n"
           "insert into staging.pending_applications (app_id, request_id, batch, action, hold_reason, source,\n"
           "  region, date, year, lat, lon, county, owner, plss, details)\n"
           f"select a.app_id, '{REQUEST}', '{BATCH}', 'correct_location', '{HOLD}', a.source,\n"
           "  a.region, a.date, a.year, f[7]::float8, f[8]::float8, a.county, a.owner, f[6],\n"
           "  jsonb_build_object('permit', f[2], 'site_id', f[3], 'site_basis', f[4], 'reported_plss', f[5],\n"
           "    'confidence', f[9], 'basis', 'county_reply_26-2393')\n"
           "from (select string_to_array(l, E'\\t') f from regexp_split_to_table($q$" + "\n".join(lines) +
           "$q$, E'\\n') l) t\njoin public.applications a on a.app_id = f[1] and a.county = 'Santa Clara';\n"
           f"do $$ begin if (select count(*) from staging.pending_applications where batch = '{BATCH}') <> {len(rows)}\n"
           "  then raise exception 'missing Santa Clara application rows'; end if; end $$;\n"
           "commit;\n")
    sys.stdout.write(sql)


if __name__ == "__main__":
    main()
