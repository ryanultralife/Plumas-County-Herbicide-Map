#!/usr/bin/env python3
"""Build application rows for the expanded Nevada County Agricultural Commissioner release.

nevada-input-lines.csv holds the use lines that are new against the December 17
export and CDPR PUR (see README.md and line-decisions.json). Rows follow
../ca1-county-ag-2026/normalize_ca1_county_ag.py.

2026 unmapped countywide lines go to nevada-inserted-rows.csv under a new
source. Late-filed pre-2026 lines go to nevada-pending-rows.csv, which is held
in staging until the statewide repair is finished. revised-lines.csv becomes
nevada-pending-revisions.csv, a product correction for an existing row.

Pounds are the sum of all active ingredients from dpr-ai-rates.csv, computed
with scraper/pur_pounds.py. Sections are placed with lib.plss_centroid.

Usage: python3 normalize_nevada_ag.py
"""
import csv, json, re, sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "scraper"))
import lib

SOURCE = "cpra-nevada-ag-2026-12-29"
PENDING_SOURCE = "cpra-nevada-ag-late-filed"
CC, COUNTY, REGION = "29", "Nevada", "central-sierra"
FILES = {"nevada-mspur": ("mspur", "MSPUR"), "nevada-pur": ("pur", "Permit use report")}
COLS = ["app_id", "source", "region", "date", "year", "lat", "lon", "county", "land_type", "owner",
        "product", "active_ingredient", "amount", "unit", "method", "activity", "project", "status",
        "acres", "loc_quality"]
EXTRA = ["file", "source_row", "reg_no", "product_qty", "product_unit", "plss", "source_status", "filed"]


def read(name):
    with (HERE / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def write(name, cols, rows):
    with (HERE / name).open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def centroid(plss):
    m = re.fullmatch(r"([A-Z])(\d{2})([NS])(\d{2})([EW])(\d{2})", plss)
    if not m:
        raise SystemExit(f"bad section {plss}")
    lat, lon, src = lib.plss_centroid(CC, *m.groups())
    if src != "cdpr":
        raise SystemExit(f"no CDPR centroid for {plss}")
    return lat, lon


def pounds(rate, qty):
    ai = rate["active_ingredient"]
    if not ai:
        return "", ""
    return ai, round(float(qty) * float(rate["lbs_ai_per_unit"]), 6)


def main():
    rates = {(r["rate_year"], r["reg_no"], r["unit"]): r for r in read("dpr-ai-rates.csv")}
    sites = {r["site_code"]: r["site_name"] for r in read("site-codes.csv")}
    inserted, pending = [], []
    for x in read("nevada-input-lines.csv"):
        tag, label = FILES[x["file"]]
        y, m, d = x["date"].split("-")
        rate = rates[(x["rate_year"], x["reg_no"], x["product_unit"])]
        ai, amt = pounds(rate, x["product_qty"])
        owner = f"{CC}{y[2:]}{x['permit']}" if x["permit"] else x["operator"]
        if x["plss"]:
            (lat, lon), lq = centroid(x["plss"]), ""
        else:
            lat, lon, lq = "", "", "unmapped-countywide"
        code = x["site_code"]
        land = lib.classify(owner=owner if x["permit"] else None, site=sites[code]) or "ag"
        project = " ".join(p for p in (label, x["document"], sites[code]) if p)
        live = y == "2026" and lq == "unmapped-countywide"
        source = SOURCE if live else PENDING_SOURCE
        if y != "2026":
            project += " (filed late, absent from CDPR PUR)"
        row = {"app_id": f"{source}:{y}-{m}:{tag}:{x['source_row']}", "source": source, "region": REGION,
               "date": f"{m}/{d}/{y}", "year": y, "lat": lat, "lon": lon, "county": COUNTY,
               "land_type": land, "owner": owner, "product": rate["product"], "active_ingredient": ai,
               "amount": amt, "unit": "lbs", "method": lib.applic_method(x["method"]) or "",
               "activity": code, "project": project, "status": "completed", "acres": x["acres"],
               "loc_quality": lq}
        row.update({k: x[k] for k in EXTRA})
        (inserted if live else pending).append(row)
    ids = [r["app_id"] for r in inserted + pending]
    if len(set(ids)) != len(ids):
        raise SystemExit("duplicate app_id")
    revisions = []
    for x in read("revised-lines.csv"):
        rate = rates[(x["rate_year"], x["new_reg_no"], x["product_unit"])]
        ai, amt = pounds(rate, x["product_qty"])
        revisions.append({**x, "new_product": rate["product"], "new_active_ingredient": ai, "new_amount": amt})
    write("nevada-inserted-rows.csv", COLS + EXTRA, inserted)
    write("nevada-pending-rows.csv", COLS + EXTRA, pending)
    write("nevada-pending-revisions.csv", list(revisions[0]), revisions)

    def summary(rows):
        return {"rows": len(rows), "lbs_ai": round(sum(r["amount"] or 0 for r in rows), 6),
                "mapped": sum(1 for r in rows if r["lat"] != ""),
                "unmapped": sum(1 for r in rows if r["lat"] == ""),
                "adjuvant_no_amount": sum(1 for r in rows if not r["active_ingredient"]),
                "by_year": dict(sorted(Counter(r["year"] for r in rows).items()))}
    doc = {"inserted": {"source": SOURCE, **summary(inserted)},
           "pending_after_repair": {"source": PENDING_SOURCE, **summary(pending)},
           "pending_revisions": len(revisions),
           "notices_of_intent": len(read("notices-of-intent.csv"))}
    (HERE / "normalize_summary.json").write_text(json.dumps(doc, indent=2) + "\n")
    print(json.dumps(doc))


if __name__ == "__main__":
    main()
