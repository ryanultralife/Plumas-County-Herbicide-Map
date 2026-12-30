#!/usr/bin/env python3
"""Append one load to data/ingest_log.json (feeds the map's "new data" bubble).

Run it after every load that changes what the site shows: new application rows,
operator names, water-testing records, or a fix to rows already on the map.
The date is the day the data went live; the summary is plain language with the
real numbers from the load (no estimates).

California (default; existing usage is unchanged):
  python build/log_ingest.py --county Placer --county Nevada --kind applications \
      --source "CDPR Pesticide Use Report 2022" --rows 25062 \
      --summary "25,062 Placer and Nevada 2022 application rows." [--date 2026-09-19] [--request placer]

Outside California (county optional; --state may be repeated):
  python build/log_ingest.py --state OR --kind other \
      --source "Oregon Department of Forestry FERNS forestry notifications, 2014-2019" \
      --rows 14521 --unit notifications \
      --summary "14,521 distinct forestry notifications of planned operations." \
      --link /states/oregon/ --staging-source-id 131 --date 2026-12-23

A missing state field means California. Repeat --staging-source-id when one
live load covers more than one staging.sources row. Logging the same staging
source again is a no-op.
"""
import argparse, datetime, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.environ.get("INGEST_LOG_PATH") or os.path.join(ROOT, "data", "ingest_log.json")

US_STATES = {
    "AL", "AK", "AZ", "AR", "CA", "CO", "CT", "DE", "FL", "GA", "HI", "ID", "IL",
    "IN", "IA", "KS", "KY", "LA", "ME", "MD", "MA", "MI", "MN", "MS", "MO", "MT",
    "NE", "NV", "NH", "NJ", "NM", "NY", "NC", "ND", "OH", "OK", "OR", "PA", "RI",
    "SC", "SD", "TN", "TX", "UT", "VT", "VA", "WA", "WV", "WI", "WY",
}


def load_log(path=PATH):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def save_log(log, path=PATH):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(log, f, indent=2, ensure_ascii=False)
        f.write("\n")
    os.replace(tmp, path)


def states_of(row):
    raw = row.get("state")
    if raw is None or raw == "":
        return ["CA"]
    if isinstance(raw, list):
        return [str(s).upper() for s in raw if str(s).strip()]
    return [str(raw).upper()]


def is_california_load(row):
    states = states_of(row)
    return bool(states) and all(s == "CA" for s in states)


def staging_ids_of(row):
    raw = row.get("staging_source_id")
    if raw is None or raw == "":
        return []
    if isinstance(raw, list):
        return [int(x) for x in raw]
    return [int(raw)]


def existing_staging_ids(log):
    found = set()
    for row in log.get("loads", []):
        found.update(staging_ids_of(row))
    return found


def normalize_states(values):
    out = []
    for value in values or []:
        code = str(value).strip().upper()
        if code not in US_STATES:
            raise ValueError("unknown state: " + str(value))
        if code not in out:
            out.append(code)
    return out


def build_row(args):
    states = normalize_states(args.state)
    outside_ca = bool(states) and any(s != "CA" for s in states)
    counties = list(args.county or [])
    if not outside_ca and not counties:
        raise ValueError("--county is required for California loads")
    row = {
        "date": args.date,
        "kind": args.kind,
        "source": args.source,
        "summary": args.summary,
    }
    if counties:
        row["counties"] = counties
    elif outside_ca:
        row["counties"] = []
    if states:
        row["state"] = states[0] if len(states) == 1 else states
    if args.rows is not None:
        row["rows"] = args.rows
    if args.unit:
        row["unit"] = args.unit
    if args.link:
        row["link"] = args.link
    if args.request:
        row["request_id"] = args.request
    ids = list(args.staging_source_id or [])
    if ids:
        row["staging_source_id"] = ids[0] if len(ids) == 1 else ids
    return row


def append_load(log, row):
    """Append row unless any of its staging source ids is already logged.

    Returns True when the row was added, False when it was skipped as a duplicate.
    """
    ids = staging_ids_of(row)
    if ids and existing_staging_ids(log).intersection(ids):
        return False
    log["loads"].append(row)
    log["loads"].sort(key=lambda r: r["date"], reverse=True)  # stable: same-day rows keep their order
    log["updated"] = max(log.get("updated", ""), row["date"])
    return True


def parse_args(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--county", action="append", help="county name as on the map; repeat for several; required for California")
    ap.add_argument("--state", action="append", help="two-letter state code; repeat for multi-state; missing means CA")
    ap.add_argument("--kind", required=True)
    ap.add_argument("--source", required=True)
    ap.add_argument("--summary", required=True)
    ap.add_argument("--rows", type=int)
    ap.add_argument("--unit", help="short public unit name, such as applications or notifications")
    ap.add_argument("--link", help="path of the live page, such as /states/oregon/")
    ap.add_argument("--staging-source-id", action="append", type=int, dest="staging_source_id",
                    help="staging.sources id; repeat when one load covers several sources")
    ap.add_argument("--date", default=datetime.date.today().isoformat())
    ap.add_argument("--request", help="id of the matching row in data/records_requests.json")
    return ap, ap.parse_args(argv)


def main(argv=None):
    ap, a = parse_args(argv)
    log = load_log()
    if a.kind not in log["kinds"]:
        ap.error("--kind must be one of: " + ", ".join(log["kinds"]))
    datetime.date.fromisoformat(a.date)
    try:
        row = build_row(a)
    except ValueError as e:
        ap.error(str(e))
    added = append_load(log, row)
    if not added:
        print("already logged:", ", ".join(str(i) for i in staging_ids_of(row)))
        return 0
    save_log(log)
    where = ", ".join(a.county) if a.county else ", ".join(normalize_states(a.state) or ["CA"])
    print("logged:", a.date, a.kind, where)
    return 0


if __name__ == "__main__":
    sys.exit(main())
