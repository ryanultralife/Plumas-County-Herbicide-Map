#!/usr/bin/env python3
"""Build public.applications rows for the City of Redding parks monthly reports.

Reads redding-parks-mspur-2020-2026.csv, skips every line that matches a CDPR
PUR line (pur-line-matches.csv) or a line already loaded as cpra-redding-reu
(earlier-load-matches.csv), and converts product quantity to pounds of all
active ingredients with dpr-ai-rates.csv. The named ingredient is the heaviest
one. Adjuvants keep a blank ingredient and amount.

Region, land type, owner and date format follow the earlier cpra-redding-reu
load. The source is new so these rows stay separate from that load. Monthly
summaries name no park, so every row is unmapped-countywide.

Usage: python3 normalize_redding_parks.py
"""
import csv, json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = "cpra-redding-parks"
COLS = ["app_id", "source", "region", "date", "year", "lat", "lon", "county", "land_type", "owner",
        "product", "active_ingredient", "amount", "unit", "method", "activity", "project", "status",
        "acres", "loc_quality"]
EXTRA = ["reported_applications", "product_qty", "product_unit", "reg_no", "source_status"]


def read(name):
    with (HERE / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def main():
    rates = {(r["reg_no"], r["unit"]): r for r in read("dpr-ai-rates.csv")}
    pur = {(r["document"], r["line"]): r for r in read("pur-line-matches.csv")}
    earlier = {(r["document"], r["line"]): r for r in read("earlier-load-matches.csv")}
    if len({r["pur_app_id"] for r in pur.values()}) != len(pur):
        raise SystemExit("a CDPR line is matched twice")
    out, st, seen = [], Counter(), set()
    for x in read("redding-parks-mspur-2020-2026.csv"):
        key = (x["document"], x["line"])
        if key in seen:
            raise SystemExit(f"repeated line {key}")
        seen.add(key)
        st["lines"] += 1
        if key in pur:
            st["in_pur:" + pur[key]["match_basis"]] += 1
            continue
        if key in earlier:
            st["in_cpra_redding_reu"] += 1
            continue
        if x["submittal_status"] != "Submitted to County" or not x["quantity"]:
            raise SystemExit(f"unmatched draft or empty line {key}")
        if not x["report_month"].startswith("2026"):
            raise SystemExit(f"unmatched line inside CDPR years {key}")
        rt = rates[(x["reg_no"], x["unit"])]
        ai = rt["active_ingredient"]
        qty = float(x["quantity"])
        amt = round(qty * float(rt["lbs_ai_per_unit"]), 6) if ai else ""
        ym = x["report_month"]
        out.append({
            "app_id": f"{SOURCE}:{ym}:{x['document']}:{x['line']}", "source": SOURCE,
            "region": "shasta-cascade", "date": f"{ym}-01", "year": ym[:4], "lat": "", "lon": "",
            "county": "Shasta", "land_type": "other", "owner": "City of Redding",
            "product": rt["product"], "active_ingredient": ai, "amount": amt, "unit": "lbs",
            "method": "", "activity": f"{x['commodity_code']} {x['commodity']}",
            "project": f"Parks MSPUR {x['document']} ({x['n_appl']} apps, {x['quantity']} {x['unit']})",
            "status": "completed", "acres": "", "loc_quality": "unmapped-countywide",
            "reported_applications": x["n_appl"], "product_qty": x["quantity"],
            "product_unit": x["unit"], "reg_no": x["reg_no"], "source_status": x["submittal_status"]})
        st["inserted"] += 1
        if not ai:
            st["adjuvant_no_amount"] += 1
    if set(pur) - seen or set(earlier) - seen:
        raise SystemExit("match list names a missing line")
    with (HERE / "redding-parks-inserted-rows.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLS + EXTRA, lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    summary = {"source": SOURCE, "rows": len(out),
               "lbs_ai": round(sum(r["amount"] or 0 for r in out), 6),
               "reported_applications": sum(int(r["reported_applications"]) for r in out),
               "counts": dict(st)}
    (HERE / "normalize_summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary))


if __name__ == "__main__":
    main()
