#!/usr/bin/env python3
"""Build public.applications rows from the Metrolink 2026 pre-emergent use record.

Reads metrolink-2026-pre-product-lines.csv, dpr-ai-rates.csv and
county-boundaries.csv and writes metrolink-2026-inserted-rows.csv and
normalize_summary.json. Lines whose spreadsheet formula is broken keep a blank
amount. A segment that crosses a county line goes to the county holding most of
its mileage, and the other county is noted.

Usage: python3 normalize_metrolink.py
"""
import csv, json, sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "scraper"))
from pur_pounds import ApplicationPounds  # noqa: E402

SOURCE = "cpra-metrolink"
COLS = ["app_id", "source", "region", "date", "year", "lat", "lon", "county", "land_type", "owner",
        "product", "active_ingredient", "amount", "unit", "method", "activity", "project", "status",
        "acres", "loc_quality"]
REGION = {"Ventura": "central-coast"}
EXTRA = ["reg_no", "product_qty", "product_unit", "segment", "source_row",
         "subdivision", "start_mp", "end_mp", "other_county", "county_miles", "mix_gallons", "tracker_gallons",
         "tracker_acres", "reported_oz", "source_formula", "flag"]


def read(name):
    with (HERE / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def assign(x, bounds):
    if " / " not in x["county"]:
        return x["county"], "", ""
    b = bounds[x["subdivision"]]
    lo, hi = sorted((float(x["start_mp"]), float(x["end_mp"])))
    m = float(b["boundary_mp"])
    assert lo < m < hi
    parts = sorted(((m - lo, b["lower_mp_county"]), (hi - m, b["higher_mp_county"])), reverse=True)
    assert {c for _, c in parts} == set(x["county"].split(" / "))
    miles = "; ".join(f"{c} {d:.2f}" for d, c in parts)
    return parts[0][1], parts[1][1], miles


def main():
    bounds = {r["subdivision"]: r for r in read("county-boundaries.csv")}
    rates = {r["reg_no"]: r for r in read("dpr-ai-rates.csv")}
    out = []
    for x in read("metrolink-2026-pre-product-lines.csv"):
        rt = rates[x["reg_no"]]
        withheld = "formula_error_amount_withheld" in x["flag"]
        county, other, miles = assign(x, bounds)
        p = ApplicationPounds()
        if rt["active_ingredient"]:
            lbs = None if withheld else float(x["reported_oz"]) * float(rt["lbs_ai_per_unit"])
            p.add(rt["active_ingredient"], rt["active_ingredient"], lbs)
        ai, amt = p.result()
        y, m, d = x["date"].split("-")
        qty = "" if withheld else x["reported_oz"]
        project = (f"Metrolink pre-emergent {x['subdivision']} MP {x['start_mp']}-{x['end_mp']}"
                   + (f" ({qty} OZ)" if qty else " (amount withheld)")
                   + "; amount calculated by the contractor from mix volume")
        if other:
            project += f"; segment also crosses {other} County"
        out.append({
            "app_id": f"{SOURCE}:{y}-{m}:pre:{x['source_row']}", "source": SOURCE,
            "region": REGION.get(county, "southern-california"), "date": f"{m}/{d}/{y}", "year": y, "lat": "", "lon": "",
            "county": county, "land_type": "other", "owner": "Quality Sprayers, Inc.",
            "product": rt["product"], "active_ingredient": ai,
            "amount": "" if amt is None else round(amt, 6), "unit": "lbs", "method": "", "activity": "40",
            "project": project,
            "status": "completed", "acres": "", "loc_quality": "unmapped-countywide",
            "reg_no": x["reg_no"], "product_qty": qty, "product_unit": "OZ", "segment": x["segment"], "source_row": x["source_row"],
            "subdivision": x["subdivision"], "start_mp": x["start_mp"], "end_mp": x["end_mp"],
            "other_county": other, "county_miles": miles, "mix_gallons": x["mix_gallons"],
            "tracker_gallons": x["tracker_gallons"], "tracker_acres": x["tracker_acres"],
            "reported_oz": x["reported_oz"], "source_formula": x["source_formula"], "flag": x["flag"]})
    with (HERE / "metrolink-2026-inserted-rows.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLS + EXTRA, lineterminator="\n")
        w.writeheader()
        w.writerows(out)

    by_prod = defaultdict(lambda: {"rows": 0, "product_oz": 0.0, "lbs_ai": 0.0})
    by_cty = defaultdict(lambda: {"rows": 0, "lbs_ai": 0.0})
    for r in out:
        a = float(r["amount"] or 0)
        b = by_prod[r["product"]]
        b["rows"] += 1
        b["product_oz"] += float(r["product_qty"] or 0)
        b["lbs_ai"] += a
        c = by_cty[r["county"]]
        c["rows"] += 1
        c["lbs_ai"] += a
    for g in (by_prod, by_cty):
        for v in g.values():
            for k in v:
                v[k] = round(v[k], 2) if k != "rows" else v[k]

    camp = defaultdict(lambda: {"logs": 0, "mix_gallons": 0.0, "acres": 0.0, "first": "9", "last": "0"})
    for r in read("metrolink-spray-logs-2022-2026.csv"):
        c = camp[r["campaign"]]
        c["logs"] += 1
        c["mix_gallons"] += float(r["mix_gallons"])
        c["acres"] += float(r["acres"])
        c["first"] = min(c["first"], r["date"])
        c["last"] = max(c["last"], r["date"])
    for c in camp.values():
        c["acres"] = round(c["acres"], 2)
    summary = {
        "request_id": "metrolink-row-herbicide",
        "release_documents": dict(Counter(r["role"] for r in read("metrolink-release-documents.csv"))),
        "applications_inserted": {
            "source": SOURCE, "rows": len(out), "lbs_ai": round(sum(float(r["amount"] or 0) for r in out), 2),
            "amount_withheld": sum(1 for r in out if "formula_error" in r["flag"]),
            "by_product": by_prod, "by_county": by_cty},
        "spray_logs": dict(sorted(camp.items())),
    }
    (HERE / "normalize_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
