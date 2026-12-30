#!/usr/bin/env python3
"""Build application rows for the Madera County Agricultural Commissioner release.

madera-input-lines.csv.gz holds the 2026 use lines and the late-filed 2022-2025
lines that are absent from CDPR PUR (see README.md and line-decisions.json).
Rows follow ../ca1-county-ag-2026/normalize_ca1_county_ag.py.

2026 rows go to public.applications as cpra-madera-ag. Late-filed pre-2026 rows
are held in staging.pending_applications as cpra-madera-ag-late-filed until the
statewide repair is finished. Pounds are the sum of all active ingredients from
dpr-ai-rates.csv. Sections are placed with lib.plss_centroid.

Usage: python3 normalize_madera_ag.py
  writes madera-inserted-rows.csv and madera-pending-rows.csv to the git-ignored
  data/raw/county-pur/madera/ and normalize_summary.json beside this script
"""
import csv, gzip, json, re, sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "scraper"))
import lib

SOURCE = "cpra-madera-ag"
PENDING_SOURCE = "cpra-madera-ag-late-filed"
CC, COUNTY, REGION = "20", "Madera", "san-joaquin-valley"
LABELS = {"mspur": "MSPUR", "pur": "Permit use report"}
RAW = ROOT / "data" / "raw" / "county-pur" / "madera"
COLS = ["app_id", "source", "region", "date", "year", "lat", "lon", "county", "land_type", "owner",
        "product", "active_ingredient", "amount", "unit", "method", "activity", "project", "status",
        "acres", "loc_quality"]
EXTRA = ["file", "source_row", "reg_no", "product_qty", "product_unit", "plss", "source_status", "filed",
         "rate_basis"]


def read(name):
    opener = gzip.open if name.endswith(".gz") else open
    with opener(HERE / name, "rt", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def centroid(plss):
    m = re.fullmatch(r"([A-Z])(\d{2})([NS])(\d{2})([EW])(\d{2})", plss)
    if not m:
        raise SystemExit(f"bad section {plss}")
    lat, lon, src = lib.plss_centroid(CC, *m.groups())
    if src != "cdpr":
        raise SystemExit(f"no CDPR centroid for {plss}")
    return lat, lon


def main():
    rates = {(r["reg_no"], r["unit"]): r for r in read("dpr-ai-rates.csv")}
    sites = {r["site_code"]: r["site_name"] for r in read("site-codes.csv")}
    held = {(r["file"], r["source_row"]): r for r in read("amount-withheld.csv")}
    places, rows = {}, []
    for x in read("madera-input-lines.csv.gz"):
        _, tag, fy = x["file"].split("-")
        y, m, d = x["date"].split("-")
        assert fy == y
        rate = rates[(x["reg_no"], x["product_unit"])]
        ai = rate["active_ingredient"]
        per = float(rate["lbs_ai_per_unit"])
        amt = round(float(x["product_qty"]) * per, 6) if ai and per else ""
        owner = f"{CC}{y[2:]}{x['permit']}" if x["permit"] else x["operator"]
        if x["plss"]:
            if x["plss"] not in places:
                places[x["plss"]] = centroid(x["plss"])
            (lat, lon), lq = places[x["plss"]], ""
        else:
            lat, lon, lq = "", "", "unmapped-countywide"
        code = x["site_code"]
        land = lib.classify(owner=owner if x["permit"] else None, site=sites[code]) or "ag"
        project = " ".join(p for p in (LABELS[tag], x["document"], sites[code]) if p)
        if y != "2026":
            project += " (filed late, absent from CDPR PUR)"
        hold = held.get((x["file"], x["source_row"]))
        if hold:
            assert (hold["reg_no"], hold["product_qty"], hold["product_unit"]) == (
                x["reg_no"], x["product_qty"], x["product_unit"])
            amt = ""
            project += f" (amount withheld, reported {x['product_qty']} {x['product_unit']} of product)"
        source = SOURCE if y == "2026" else PENDING_SOURCE
        row = {"app_id": f"{source}:{y}-{m}:{tag}:{x['source_row']}", "source": source, "region": REGION,
               "date": f"{m}/{d}/{y}", "year": y, "lat": lat, "lon": lon, "county": COUNTY,
               "land_type": land, "owner": owner, "product": rate["product"], "active_ingredient": ai,
               "amount": amt, "unit": "lbs", "method": lib.applic_method(x["method"]) or "",
               "activity": code, "project": project, "status": "completed", "acres": x["acres"],
               "loc_quality": lq, "rate_basis": rate["basis"]}
        row.update({k: x[k] for k in EXTRA if k != "rate_basis"})
        rows.append(row)
    if len({r["app_id"] for r in rows}) != len(rows):
        raise SystemExit("duplicate app_id")
    RAW.mkdir(parents=True, exist_ok=True)
    for name, src in (("madera-inserted-rows.csv", SOURCE), ("madera-pending-rows.csv", PENDING_SOURCE)):
        with (RAW / name).open("w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=COLS + EXTRA, lineterminator="\n")
            w.writeheader()
            w.writerows(r for r in rows if r["source"] == src)

    def summary(rs):
        return {"rows": len(rs), "lbs_ai": round(sum(r["amount"] or 0 for r in rs), 2),
                "mapped": sum(1 for r in rs if r["lat"] != ""),
                "unmapped": sum(1 for r in rs if r["lat"] == ""),
                "adjuvant_no_amount": sum(1 for r in rs if not r["active_ingredient"]),
                "ingredient_without_amount": sum(1 for r in rs if r["active_ingredient"] and r["amount"] == ""),
                "rate_basis": dict(sorted(Counter(r["rate_basis"] for r in rs).items()))}
    files = defaultdict(list)
    for r in rows:
        files[r["file"]].append(r)
    live = [r for r in rows if r["source"] == SOURCE]
    held_rows = [r for r in rows if r["source"] == PENDING_SOURCE]
    doc = {"inserted": {"source": SOURCE, **summary(live), "sections": len({r["plss"] for r in live if r["plss"]})},
           "pending_after_repair": {"source": PENDING_SOURCE, **summary(held_rows)},
           "files": {k: summary(v) for k, v in sorted(files.items())}}
    (HERE / "normalize_summary.json").write_text(json.dumps(doc, indent=2) + "\n")
    print(json.dumps({k: doc[k] for k in ("inserted", "pending_after_repair")}))


if __name__ == "__main__":
    main()
