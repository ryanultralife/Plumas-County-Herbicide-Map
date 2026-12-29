#!/usr/bin/env python3
"""Build public.applications rows for the CA-1 county agricultural commissioner batch.

ca1-input-lines.csv holds the use lines selected from the county CalAgPermits
exports (see README.md and line-decisions.json). It carries no license numbers,
addresses, submitter names or private individuals' names. source_row is the
sheet row in the county's export.

Rows follow the statewide CDPR PUR loads: owner is the 11-character permit id
[county][yy][permit] when a permit is given (otherwise the operator's public
business name), activity is the CDPR site code, amount is the sum of active-
ingredient pounds from dpr-ai-rates.csv, adjuvants keep a blank active
ingredient and amount, acres only when the treated area is in acres, and the
reported application method is kept.

A row is mapped when the line itself carries a PLSS section, or when its permit
lists exactly one section for that year (permit-single-section.csv). Other rows
are unmapped-countywide.

Lines listed in amount-withheld.csv keep their reported product quantity but get a blank
amount; no substitute is estimated.

Usage: python data/incoming/2026-12/ca1-county-ag-2026/normalize_ca1_county_ag.py
"""
import csv, json, os, sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
sys.path.insert(0, os.path.join(ROOT, "scraper"))
sys.path.insert(0, os.path.join(ROOT, "build"))
import lib
from ingest_pur_statewide import county_maps

# file -> (county code, source, tracker item, app_id tag, project label)
FILES = {
    "colusa-mspur": ("06", "cpra-colusa-ag", "colusa-ag-sites", "mspur", "MSPUR"),
    "alpine-mspur": ("02", "cpra-alpine-ag", "eldorado-ag-pur-2024", "mspur", "MSPUR"),
    "el-dorado-mspur": ("09", "cpra-el-dorado-ag", "eldorado-ag-pur-2024", "mspur", "MSPUR"),
    "el-dorado-pur": ("09", "cpra-el-dorado-ag", "eldorado-ag-pur-2024", "pur", "Permit use report"),
    "placer-mspur": ("31", "cpra-placer-ag", "placer-ag-pur-2024", "mspur", "MSPUR"),
    "yolo-mspur": ("57", "cpra-yolo-county-ag", "yolo-ag-sites", "mspur", "MSPUR"),
    "nevada-mspur": ("29", "cpra-nevada-ag", "nevada-ag-pur-2024", "mspur", "MSPUR"),
    "nevada-pur": ("29", "cpra-nevada-ag", "nevada-ag-pur-2024", "pur", "Permit use report"),
    "nevada-prodag": ("29", "cpra-nevada-ag", "nevada-ag-pur-2024", "prodag", "Production ag monthly summary"),
    "santa-cruz-mspur": ("44", "cpra-santa-cruz-ag", "santa-cruz-ag-sites", "mspur", "MSPUR"),
}
COLS = ["app_id", "source", "region", "date", "year", "lat", "lon", "county", "land_type", "owner",
        "product", "active_ingredient", "amount", "unit", "method", "activity", "project", "status",
        "acres", "loc_quality"]
EXTRA = ["file", "source_row", "reg_no", "product_qty", "product_unit", "plss", "source_status"]
PLACE = {"specific": "approx-permit-site-section", "various": "low-permit-reference-section"}

# San Benito County Water District: 2025 completion-notice lines with no CDPR counterpart.
SB_NOTICES = [
    ("2025-07-30", "REC-9544611", 20, [
        (2, "70506-310-AA-1381", "10"), (3, "1051080-50009-AA", "5"),
        (4, "90930-50011-AA", "10"), (5, "90930-50005-AA", "0.16")]),
    ("2025-11-11", "PUR-16325483", 55, [
        (1, "42750-126-AA", "27.5"), (2, "524-549-AA", "27.5"), (3, "19713-36-AA", "55"),
        (4, "1051226-50011-AA", "55"), (5, "90930-50011-AA", "20.63"), (6, "90930-50005-AA", "0.22")]),
]


def read(name):
    with open(os.path.join(HERE, name), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def write(name, cols, rows):
    with open(os.path.join(HERE, name), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def centroid(county_cd, plss):
    key = (county_cd or "") + (plss or "")
    lat, lon, src = lib.co_mtrs_centroid(key)
    return lat, lon, src


def pounds(rate, qty):
    ai = rate["active_ingredient"]
    if not ai:
        return "", ""
    return ai, round(float(qty) * float(rate["lbs_ai_per_unit"]), 6)


def main():
    cmap = county_maps()
    rates = {(r["reg_no"], r["unit"]): r for r in read("dpr-ai-rates.csv")}
    sites = {r["site_code"]: r["site_name"] for r in read("site-codes.csv")}
    single = {(r["county_cd"], r["permit"], r["year"]): r for r in read("permit-single-section.csv")}
    held = {(r["file"], r["source_row"]): r for r in read("amount-withheld.csv")}
    out, names = [], {}
    stats = defaultdict(Counter)
    lbs = defaultdict(float)
    for x in read("ca1-input-lines.csv"):
        cc, source, item, tag, label = FILES[x["file"]]
        county, region = cmap[cc]
        y, m, d = x["date"].split("-")
        rate = rates[(x["reg_no"], x["product_unit"])]
        ai, amt = pounds(rate, x["product_qty"])
        hold = held.get((x["file"], x["source_row"]))
        if hold:
            assert (hold["reg_no"], hold["product_qty"], hold["product_unit"]) == (x["reg_no"], x["product_qty"], x["product_unit"])
            amt = ""
        owner = f"{cc}{y[2:]}{x['permit']}" if x["permit"] else x["operator"]
        if owner and x["operator"]:
            names[owner] = (x["operator"], county, source)
        plss, lq, lat, lon = x["plss"], "", "", ""
        if not plss and x["permit"] and (cc, x["permit"], y) in single:
            sp = single[(cc, x["permit"], y)]
            plss, lq = sp["plss"], PLACE[sp["scope"]]
        if plss:
            lat, lon, src = centroid(cc, plss)
            if src == "approx" and not lq:
                lq = "approx-plss-centroid"
        else:
            lq = "unmapped-countywide"
        code = x["site_code"]
        land = lib.classify(owner=owner if x["permit"] else None, site=sites.get(code, "")) or "ag"
        project = " ".join(p for p in (label, x["document"], sites.get(code, "")) if p)
        if y != "2026":
            project += " (filed late, absent from CDPR PUR)"
        if rate["basis"] == "no_dpr_reference":
            project += " (active ingredient unknown)"
        if hold:
            project += f" (amount withheld, reported {x['product_qty']} {x['product_unit']} of product)"
        out.append({
            "app_id": f"{source}:{y}-{m}:{tag}:{x['source_row']}", "source": source, "region": region,
            "date": f"{m}/{d}/{y}", "year": y, "lat": lat, "lon": lon, "county": county,
            "land_type": land, "owner": owner, "product": rate["product"], "active_ingredient": ai,
            "amount": amt, "unit": "lbs", "method": lib.applic_method(x["method"]) or "",
            "activity": code, "project": project, "status": "completed", "acres": x["acres"],
            "loc_quality": lq, "file": x["file"], "source_row": x["source_row"], "reg_no": x["reg_no"],
            "product_qty": x["product_qty"], "product_unit": x["product_unit"], "plss": plss,
            "source_status": x["source_status"]})
        st = stats[x["file"]]
        st["inserted"] += 1
        st["mapped" if plss else "unmapped"] += 1
        st[lq or "reported_section"] += 1
        if y != "2026":
            st["pre_2026"] += 1
        if hold:
            st["amount_withheld"] += 1
        if not ai:
            st["ai_unknown" if rate["basis"] == "no_dpr_reference" else "adjuvant"] += 1
        lbs[x["file"]] += amt or 0
    sb_owner = "SAN BENITO COUNTY WATER DISTRICT"
    for date, doc, acres, prods in SB_NOTICES:
        y, m, d = date.split("-")
        for ln, reg, qty in prods:
            rate = rates[(reg, "GA")]
            ai, amt = pounds(rate, qty)
            out.append({
                "app_id": f"cpra-sbcwd:{y}-{m}:{doc}:{ln}", "source": "cpra-sbcwd", "region": "bay-area",
                "date": f"{m}/{d}/{y}", "year": y, "lat": "", "lon": "", "county": "San Benito",
                "land_type": "other", "owner": sb_owner, "product": rate["product"],
                "active_ingredient": ai, "amount": amt, "unit": "lbs", "method": "Ground",
                "activity": "40", "project": f"Use report {doc} RIGHTS OF WAY", "status": "completed",
                "acres": acres, "loc_quality": "unmapped-countywide", "file": "sbcwd-2025-notices",
                "source_row": ln, "reg_no": reg, "product_qty": qty, "product_unit": "GA", "plss": "",
                "source_status": "completion notice"})
            stats["sbcwd-2025-notices"].update(inserted=1, unmapped=1)
            lbs["sbcwd-2025-notices"] += amt or 0
    if len({r["app_id"] for r in out}) != len(out):
        sys.exit("duplicate app_id")
    write("ca1-inserted-rows.csv", COLS + EXTRA, out)
    with open(os.path.join(HERE, "ca1-operator-names.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["operator_id", "name", "county", "source"])
        for k in sorted(names):
            nm, county, source = names[k]
            if k == nm:  # license-only operators appear in several counties
                w.writerow([k, nm, "", "cpra-ca1-county-ag"])
            else:
                w.writerow([k, nm, county, source])
    summ = {k: {**dict(v), "lbs": round(lbs[k], 2)} for k, v in stats.items()}
    total = {key: sum(v.get(key, 0) for v in summ.values()) for key in ("inserted", "mapped", "unmapped", "pre_2026", "adjuvant", "ai_unknown", "amount_withheld")}
    total["lbs"] = round(sum(lbs.values()), 2)
    with open(os.path.join(HERE, "normalize_summary.json"), "w", encoding="utf-8") as f:
        json.dump({"total": total, "files": summ}, f, indent=1)
        f.write("\n")
    print(json.dumps(total))


if __name__ == "__main__":
    main()
