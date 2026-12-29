#!/usr/bin/env python3
"""Build public.applications rows for the City of Moreno Valley release.

Reads the Parks monthly report lines, skips every line that matches a CDPR
PUR line (pur-line-matches.csv), and converts product quantity to pounds of
all active ingredients with dpr-ai-rates.csv. The named ingredient is the
heaviest one.

The Greentech Landscape reports are the contractor's Riverside County
summaries and name no customer. Their 2026 pounds are written to
greentech-line-pounds.csv for reference and are not inserted. A line in
amount-withheld.csv keeps its reported quantity and gets a blank amount.

Region, land type, activity and date format follow the existing Riverside
monthly summary load cpra-rcfcwcd. Monthly summaries name no site, so every
row is unmapped-countywide.

The Mariposa Landscapes use log is a customer log inside the contractor's
countywide reporting. Its pounds are written to mariposa-line-pounds.csv.
normalize_mariposa_2026.py builds the 2026 application rows from them.

Usage: python3 normalize_moreno_valley.py
"""
import csv, json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCES = (
    ("parks-mspur-2020-2026.csv", "cpra-moreno-valley-parks", "City of Moreno Valley", "Parks MSPUR"),
)
COLS = ["app_id", "source", "region", "date", "year", "lat", "lon", "county", "land_type", "owner",
        "product", "active_ingredient", "amount", "unit", "method", "activity", "project", "status",
        "acres", "loc_quality"]
EXTRA = ["reported_applications", "product_qty", "product_unit", "reg_no", "source_status"]


def read(name):
    with (HERE / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def write(name, cols, rows):
    with (HERE / name).open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def main():
    rates = {(r["reg_no"], r["unit"]): r for r in read("dpr-ai-rates.csv")}
    pur = {(r["document"], r["line"]): r for r in read("pur-line-matches.csv")}
    held = {(r["document"], r["line"]): r for r in read("amount-withheld.csv")}
    if len({r["pur_app_id"] for r in pur.values()}) != len(pur):
        raise SystemExit("a CDPR line is matched twice")
    out, seen, summary = [], set(), {}
    for name, source, owner, label in SOURCES:
        st, rows = Counter(), []
        for x in read(name):
            key = (x["document"], x["line"])
            if key in seen:
                raise SystemExit(f"repeated line {key}")
            seen.add(key)
            st["lines"] += 1
            if key in pur:
                st["in_pur:" + pur[key]["match_basis"]] += 1
                continue
            if x["submittal_status"] != "Submitted to County" or not x["quantity"]:
                raise SystemExit(f"unmatched draft or empty line {key}")
            ym = x["report_month"]
            if not ym.startswith("2026"):
                raise SystemExit(f"unmatched line inside CDPR years {key}")
            rt = rates[(x["reg_no"], x["unit"])]
            if key in held:
                raise SystemExit(f"withheld line would be inserted {key}")
            amt = round(float(x["quantity"]) * float(rt["lbs_ai_per_unit"]), 6)
            project = f"{label} {x['document']} ({x['n_appl']} apps, {x['quantity']} {x['unit']})"
            rows.append({
                "app_id": f"{source}:{ym}:{x['document']}:{x['line']}", "source": source,
                "region": "southern-california", "date": f"{ym[5:]}/01/{ym[:4]}", "year": ym[:4],
                "lat": "", "lon": "", "county": "Riverside", "land_type": "other", "owner": owner,
                "product": rt["product"], "active_ingredient": rt["active_ingredient"], "amount": amt,
                "unit": "lbs", "method": "", "activity": x["commodity_code"], "project": project,
                "status": "completed", "acres": "", "loc_quality": "unmapped-countywide",
                "reported_applications": x["n_appl"], "product_qty": x["quantity"],
                "product_unit": x["unit"], "reg_no": x["reg_no"], "source_status": x["submittal_status"]})
            st["inserted"] += 1
        summary[source] = {"rows": len(rows), "lbs_ai": round(sum(r["amount"] or 0 for r in rows), 6),
                           "reported_applications": sum(int(r["reported_applications"]) for r in rows),
                           "counts": dict(st)}
        out += rows
    gt, gst = [], Counter()
    for x in read("greentech-mspur-2023-2026.csv"):
        key = (x["document"], x["line"])
        if key in seen:
            raise SystemExit(f"repeated line {key}")
        seen.add(key)
        gst["lines"] += 1
        if key in pur:
            gst["in_pur:" + pur[key]["match_basis"]] += 1
            continue
        if x["submittal_status"] != "Submitted to County" or not x["report_month"].startswith("2026"):
            raise SystemExit(f"unexpected unmatched Greentech line {key}")
        rt = rates[(x["reg_no"], x["unit"])]
        lbs = round(float(x["quantity"]) * float(rt["lbs_ai_per_unit"]), 6)
        if key in held:
            lbs = ""
            gst["amount_withheld"] += 1
        gt.append({"document": x["document"], "line": x["line"], "report_month": x["report_month"],
                   "product": rt["product"], "reg_no": x["reg_no"], "reported_applications": x["n_appl"],
                   "product_qty": x["quantity"], "product_unit": x["unit"],
                   "active_ingredient": rt["active_ingredient"], "lbs_ai": lbs,
                   "match_basis": "unlinked_2026_countywide_scope"})
        gst["reference_only"] += 1
    write("greentech-line-pounds.csv", list(gt[0]), gt)

    if set(pur) - seen or set(held) - seen:
        raise SystemExit("match or withheld list names a missing line")
    write("moreno-valley-inserted-rows.csv", COLS + EXTRA, out)

    ref, by_year, basis = [], Counter(), Counter()
    for x in read("mariposa-use-log-2023-2026.csv"):
        rt = rates[(x["reg_no"], x["unit"])]
        lbs = round(float(x["quantity"]) * float(rt["lbs_ai_per_unit"]), 6)
        by_year[x["report_month"][:4]] += lbs
        basis[x["match_basis"]] += 1
        ref.append({"document": x["document"], "line": x["line"], "report_month": x["report_month"],
                    "product": rt["product"], "reg_no": x["reg_no"], "product_qty": x["quantity"],
                    "product_unit": x["unit"], "active_ingredient": rt["active_ingredient"], "lbs_ai": lbs,
                    "pur_app_id": x["pur_app_id"], "match_basis": x["match_basis"]})
    write("mariposa-line-pounds.csv", list(ref[0]), ref)

    doc = {"rows": len(out), "lbs_ai": round(sum(r["amount"] or 0 for r in out), 6), "sources": summary,
           "greentech_reference_only": {"lines": len(gt), "lbs_ai": round(sum(r["lbs_ai"] or 0 for r in gt), 6),
                                        "reported_applications": sum(int(r["reported_applications"]) for r in gt),
                                        "counts": dict(gst)},
           "mariposa_reference_only": {"lines": len(ref),
                                       "lbs_ai_by_year": {y: round(v, 6) for y, v in sorted(by_year.items())},
                                       "match_basis": dict(sorted(basis.items()))}}
    (HERE / "normalize_summary.json").write_text(json.dumps(doc, indent=2) + "\n")
    print(json.dumps(doc))


if __name__ == "__main__":
    main()
