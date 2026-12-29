#!/usr/bin/env python3
"""Build public.applications rows for the CA-2 agency monthly summary batch.

Reads the cleaned agency monthly summary CSVs next to this folder, drops
zero-use, rejected, draft and inert lines, skips every line that matches a
CDPR PUR line (pur-line-matches.csv, matched on permit or contractor,
month, registration number and product quantity), skips known overlaps with
other releases, and converts product quantity to pounds of the main active
ingredient sum with dpr-ai-rates.csv. Adjuvants keep a blank AI and amount, as in
the statewide PUR loads. No application method is recorded on the monthly
summaries, so method stays blank there. These records have no usable site,
so every row is unmapped-countywide.

Usage: python normalize_ca2_mspur.py
"""
import csv, json, sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import sources

# item: (source, county code, county, region, fixed owner or None)
ITEMS = {
    "amador-pw-roadside": ("cpra-amador-pw", "03", "Amador", "central-sierra", None),
    "butte-pw-roadside": ("cpra-butte-pw", "04", "Butte", "northern-sierra", None),
    "glenn-pw-roadside": ("cpra-glenn-pw", "11", "Glenn", "shasta-cascade", None),
    "kings-pw-herbicide": ("cpra-kings-pw", "16", "Kings", "san-joaquin-valley", None),
    "mariposa-pw-roadside": ("cpra-mariposa-pw", "22", "Mariposa", "central-sierra", "CENTRAL SIERRA PEST CONTROL"),
    "midpen-herbicide": ("cpra-midpen", "43", "Santa Clara", "bay-area", None),
    "paradise-roadside": ("cpra-paradise-pw", "04", "Butte", "northern-sierra", "PARADISE PUBLIC WORKS (CONTRACTOR)"),
    "rcfcwcd-herbicide": ("cpra-rcfcwcd", "33", "Riverside", "southern-california", None),
    "sac-dot-roadside": ("cpra-sac-dot", "34", "Sacramento", "sacramento-valley", None),
    "sac-dwr-drainage": ("cpra-sac-dwr", "34", "Sacramento", "sacramento-valley", None),
    "sbcwd-canal-herbicide": ("cpra-sbcwd", "35", "San Benito", "bay-area", "SAN BENITO COUNTY WATER DISTRICT"),
    "sd-dpw-roadside": ("cpra-sd-dpw", "37", "San Diego", "southern-california", None),
    "shasta-ag": ("cpra-shasta-ag", "45", "Shasta", "shasta-cascade", None),
    "shasta-rss": ("cpra-shasta-redding-spray", "45", "Shasta", "shasta-cascade", "REDDING SPRAY SERVICE"),
    "sj-pw-roadside": ("cpra-sj-pw", "39", "San Joaquin", "san-joaquin-valley", None),
    "stanislaus-pw-roadside": ("cpra-stanislaus-pw", "50", "Stanislaus", "san-joaquin-valley", None),
    "yolo-ag-roadside": ("cpra-yolo-ag", "57", "Yolo", "sacramento-valley", None),
    "yuba-water-herbicide": ("cpra-yuba-water", "58", "Yuba", "northern-sierra", None),
}
NAMES = {
    "0300238": "AMADOR COUNTY PUBLIC WORKS DEPARTMENT", "0405016": "BUTTE CO. PUBLIC WORKS",
    "1100150": "GLENN COUNTY VEM", "1600654": "KINGS CO. PUBLIC WORKS, PARKS",
    "430396U": "MIDPENINSULA REGIONAL OPEN SPACE DISTRICT",
    "3315100": "RIVERSIDE COUNTY FLOOD CONTROL AND WATER CONSERVATION DISTRICT",
    "3400072": "SACRAMENTO COUNTY TRANSPORTATION", "3401601": "SACRAMENTO COUNTY DEPT. TRANSPORTATION",
    "3401283": "SACRAMENTO COUNTY DEPT. WATER RESOURCES", "37N0343": "SAN DIEGO AWM, COUNTY OF",
    "4500001": "SHASTA COUNTY DEPT OF AG", "3900683": "SAN JOAQUIN CO. PUBLIC WORKS / CHANNEL MAINTENANCE",
    "5005528": "STANISLAUS CO. PUBLIC WORKS", "570000A": "YOLO COUNTY AGRICULTURE DEPT",
    "5800930": "YUBA WATER AGENCY (COLGATE)",
}
UNIT = {"GALLON": "GA", "GA": "GA", "OUNCE": "OZ", "OZ": "OZ", "QUART": "QT", "QT": "QT",
        "PT": "PT", "POUNDS": "LB", "LB": "LB", "LITERS": "LI", "MILLILITERS": "ML"}
LAND = {"65000": "ag", "80": "ag"}
DPW = {"METHOD 240SL": "METHOD 240SL", "TELAR XP": "TELAR XP", "MILESTONE": "MILESTONE",
       "WEEDONE LV4": "WEEDONE", "GARLON 4 ULTRA": "GARLON 4", "TRANSLINE": "TRANSLINE",
       "RANGER PRO": "RANGER PRO"}
COLS = ["app_id", "source", "region", "date", "year", "lat", "lon", "county", "land_type", "owner",
        "product", "active_ingredient", "amount", "unit", "method", "activity", "project", "status",
        "acres", "loc_quality"]
EXTRA = ["item", "reported_applications", "product_qty", "product_unit", "reg_no", "source_status"]

def doc_of(x):
    return x["doc"] or f"{x['year']}-{x['month']:02d}"

def read(name):
    with (HERE / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))

def shasta_dpw_2026():
    seen = set()
    for r in sources.rows("shasta/shasta-26-2510-dpw-applications.csv"):
        if r["year"] == "2026":
            seen.add((int(r["date"][5:7]), DPW[r["product"]]))
    return seen

def main():
    rates = {(r["reg_no"], r["unit"]): r for r in read("dpr-ai-rates.csv")}
    pur = {(r["item"], r["document"], r["line"]): r["pur_app_id"] for r in read("pur-line-matches.csv")}
    dpw = shasta_dpw_2026()
    out, names, stats = [], {}, defaultdict(Counter)
    seen = set()
    for item, lines in sources.load_all().items():
        source, cc, county, region, fixed = ITEMS[item]
        st = stats[item]
        for x in lines:
            st["lines"] += 1
            if x["drop"]:
                st[x["drop"]] += 1
                continue
            doc = doc_of(x)
            hit = pur.get((item, doc, x["lineno"]))
            note = ""
            if hit:
                if item == "stanislaus-pw-roadside" and x["year"] == 2025:
                    note = f" (CDPR {hit}, not loaded for Stanislaus)"
                else:
                    st["in_pur"] += 1
                    continue
            if item == "yolo-ag-roadside" and doc.startswith("form") and (x["year"], x["month"], x["reg"]) == (2021, 1, "34704-50045-AA"):
                st["cross_file_duplicate"] += 1
                continue
            if item == "midpen-herbicide" and x["permit"] == "4301290":
                st["in_cpra_san_mateo_ag"] += 1
                continue
            if item == "yuba-water-herbicide" and x["permit"] == "2901020":
                st["left_for_nevada_county"] += 1
                continue
            if doc == "WEB264316092":
                st["probable_duplicate"] += 1
                continue
            if item == "shasta-ag":
                p = x["product"].replace("4ULTRA", "4 ULTRA")
                if any(m == x["month"] and k in p for m, k in dpw):
                    st["overlaps_cpra_shasta_ag_dpw"] += 1
                    continue
            u = UNIT[x["unit"].upper()]
            rt = rates[(x["reg"], u)]
            key = (item, x["permit"], x["year"], x["month"], doc, x["lineno"])
            if key in seen:
                raise SystemExit(f"repeated line {key}")
            seen.add(key)
            owner = fixed or f"{cc}{x['year'] % 100:02d}{x['permit']}"
            names[owner] = (fixed or NAMES[x["permit"]], county, source)
            ym = f"{x['year']}-{x['month']:02d}"
            date = "03/20/2026" if item == "sbcwd-canal-herbicide" else f"{x['month']:02d}/01/{x['year']}"
            method = "Ground" if item == "sbcwd-canal-herbicide" else ""
            ai = rt["active_ingredient"]
            amt = round(x["qty"] * float(rt["lbs_ai_per_unit"]), 6) if ai else ""
            out.append({
                "app_id": f"{source}:{ym}:{doc}:{x['lineno']}", "source": source, "region": region,
                "date": date, "year": x["year"], "lat": "", "lon": "", "county": county,
                "land_type": LAND.get(x["code"], "other"), "owner": owner, "product": rt["product"],
                "active_ingredient": ai, "amount": amt, "unit": "lbs", "method": method,
                "activity": x["code"], "project": f"{'Use report' if method else 'MSPUR'} {doc} {x['comm']}".strip() + note,
                "status": "completed", "acres": x["acres"] or "", "loc_quality": "unmapped-countywide",
                "item": item, "reported_applications": x["n_appl"], "product_qty": x["qty"],
                "product_unit": u, "reg_no": x["reg"], "source_status": x["status"]})
            st["inserted"] += 1
            stats[item]["lbs"] = round(stats[item]["lbs"] + (amt or 0), 6)
    if len({r["app_id"] for r in out}) != len(out):
        raise SystemExit("duplicate app_id")
    with (HERE / "ca2-inserted-rows.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLS + EXTRA, lineterminator="\n")
        w.writeheader(); w.writerows(out)
    with (HERE / "ca2-operator-names.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["operator_id", "name", "county", "source"])
        for k in sorted(names):
            w.writerow([k, *names[k]])
    summ = {k: dict(v) for k, v in stats.items()}
    (HERE / "normalize_summary.json").write_text(json.dumps(
        {"rows": len(out), "lbs_ai": round(sum(r["amount"] or 0 for r in out), 3), "items": summ}, indent=2) + "\n")
    print(len(out), "rows")

if __name__ == "__main__":
    main()
