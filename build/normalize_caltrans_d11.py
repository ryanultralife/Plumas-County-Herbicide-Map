#!/usr/bin/env python3
"""Caltrans District 11 IMMS work order daily work date report, activities C21040 and E12040, 2020-2026.

Source: "IMMS Work Order - Daily Work Date" report for District 11, charge dates 01/01/2020 to
12/10/2026, run 12/11/2026 (160 pages), released on Caltrans records request R056706-120426.
One row per work order and charge date. The report has no product or quantity columns; product
names and amounts appear only occasionally inside the free-text Comments column.

The Comments column is read only to set yes/no flags (maintenance or yard work, "no spray",
a product name mentioned, a quantity mentioned, contractor mentioned). The comment text itself is
never written, because it names crew members, contractors and truck numbers.

Placement reuses the District 3 normalizer's postmile functions (build/normalize_caltrans_d3.py)
on Caltrans' public SHN_Postmiles layer for District 11 (cached, git-ignored). Where the range
midpoint falls in a gap of the layer but both ends are on it, the average of the two end points is
used and labelled low-gap-endpoint-average. Nothing is geocoded from text.

These are work-order activity rows, not applications: there is no product amount for most rows,
so no applications-schema file is written.

Usage (from the repo root):
    python build/normalize_caltrans_d11.py <path-to-D11_DWD_Spray_report.pdf> [--out DIR] [--shn-cache FILE]
Requires: poppler-utils (pdftotext -bbox).
"""
import argparse, collections, csv, html, io, json, os, re, subprocess, sys, time, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HERE = os.path.join(ROOT, "data", "incoming", "2026-12", "caltrans-d11")
sys.path.insert(0, os.path.join(ROOT, "build"))
import normalize_caltrans_d3 as d3

SOURCE = "cpra-caltrans-d11"
SHN_URL = "https://caltrans-gis.dot.ca.gov/arcgis/rest/services/CHhighway/SHN_Postmiles/FeatureServer/0"
CNAME = {"SD": "San Diego", "IMP": "Imperial"}
PFX = dict(d3.PFX, NPM="N")

PRODUCTS = ["ROUNDUP", "ROUND UP", "ROUND-UP", "PROMAX", "ACCORD", "MILESTONE", "ESPLANADE", "DIMENSION", "GARLON",
            "VASTLAN", "TELAR", "OUST", "GALLERY", "REWARD", "LONTREL", "FUSILADE", "PATHFINDER", "SPECTICLE",
            "LANDMARK", "MERIT", "VAQUERO", "ACTIVATOR", "GLYPHOSATE", "RANGER", "RODEO", "AQUAMASTER", "QUEST",
            "GROUNDED", "PAYLOAD", "POLARIS", "HABITAT", "TRANSLINE", "VISTA", "PORTFOLIO", "MATRIX", "CLEANTRAXX"]
QTY = re.compile(r"\b\d+(?:\.\d+)?\s*(?:GAL|GALLONS?|OZ|OUNCES?|FLOZ|LBS?|POUNDS?|QTS?|QUARTS?|PTS?|PINTS?)\b")
MAINT = re.compile(r"RIG\s+A?MAINT|MAINTENANCE DAY|\bDECON|DECONTAMINAT|\bCALIBRAT|\bBIT INSPECTION|TRANSFER CHEMICAL|"
                   r"NO SPRAY|SUPPORT DAY|UNABLE TO SPRAY|DOWNED SPRAY RIG")
NOSPRAY = re.compile(r"NO SPRAY|DID NOT SPRAY|UNABLE TO SPRAY|NOT BE ABLE TO")


def words_by_page(pdf):
    n = int(subprocess.run(["pdfinfo", pdf], capture_output=True, text=True).stdout.split("Pages:")[1].split()[0])
    for pg in range(1, n + 1):
        x = subprocess.run(["pdftotext", "-bbox", "-f", str(pg), "-l", str(pg), pdf, "-"],
                           capture_output=True, text=True).stdout
        ws = [(float(a), float(b), html.unescape(t).replace("&amp", "&")) for a, b, t in
              re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="[\d.]+" yMax="[\d.]+">([^<]*)</word>', x)]
        yield pg, ws
    return n


def parse(pdf):
    recs, pages = [], 0
    for pg, ws in words_by_page(pdf):
        pages = pg
        starts = sorted([w for w in ws if w[0] < 60 and re.fullmatch(r"\d{7}", w[2])], key=lambda w: w[1])
        for i, s in enumerate(starts):
            y0 = s[1] - 3
            y1 = starts[i + 1][1] - 3 if i + 1 < len(starts) else 600
            # drop the "Page N of 160" footer (its number can sit under the To PM column)
            foot = [w[1] for w in ws if w[2] == "Page" and w[1] > 540]
            ftop = min(foot) - 2 if foot else 580
            blk = [w for w in ws if y0 <= w[1] < y1 and w[1] < ftop]
            def col(lo, hi):
                ww = sorted([w for w in blk if lo <= w[0] < hi], key=lambda w: (round(w[1]), w[0]))
                return " ".join(w[2] for w in ww)
            recs.append(dict(page=pg, wo=s[2], resp=col(60, 105), activity=col(105, 145), desc=col(145, 240),
                             unit=col(240, 305), frm=col(305, 345), to=col(345, 386), comments=col(386, 730),
                             date=col(730, 800)))
    return recs, pages


def pm(s):
    """'RPM . 115' -> ('R', 0.115); ('PM',) -> ('', None)."""
    t = re.sub(r"\s*Page.*", "", s).split()
    if not t:
        return "", None
    pre = PFX.get(t[0], "?")
    num = "".join(t[1:])
    try:
        return pre, float(num)
    except ValueError:
        return pre, None


def fmt_pm(v):
    return "" if v is None else ("%g" % v)


def load_shn(cache):
    if not os.path.exists(cache):
        os.makedirs(os.path.dirname(cache), exist_ok=True)
        q = urllib.parse.urlencode({"where": "District=11", "outFields": "*", "returnGeometry": "true",
                                    "returnM": "true", "outSR": "4326", "f": "json"})
        for attempt in range(5):
            try:
                req = urllib.request.Request(SHN_URL + "/query?" + q, headers={"User-Agent": "SprayMap transparency project"})
                data = urllib.request.urlopen(req, timeout=120).read()
                if b'"features"' in data:
                    open(cache, "wb").write(data)
                    break
            except Exception as e:
                print("SHN fetch retry:", e, file=sys.stderr)
            time.sleep(5 * (attempt + 1))
        else:
            sys.exit("could not fetch SHN_Postmiles for District 11")
    d = json.load(open(cache))
    idx = collections.defaultdict(list)
    for f in d["features"]:
        a, g = f["attributes"], f["geometry"]["paths"][0]
        indep = a["AlignCode"].lower().endswith("independent")
        idx[(a["County"], a["Route"], a["PMPrefix"])].append(
            {"b": a["bPM"], "e": a["ePM"], "indep": indep, "pts": [(p[1], p[0], p[2]) for p in g]})
    return idx


def place(idx, county, route, fp, tp):
    d3.CNAME.setdefault(county, CNAME.get(county, county))
    road = f"11-{county}-{route:03d}"
    pl = d3.place(idx, road, fp, tp)
    if pl.get("reason", "").startswith("postmile not") and fp[1] is not None and tp[1] is not None:
        e1 = d3.point_at(idx, county, route, fp[0], fp[1])
        e2 = d3.point_at(idx, county, route, tp[0], tp[1])
        if e1 and e2:
            return {"lat": round((e1[0] + e2[0]) / 2, 6), "lon": round((e1[1] + e2[1]) / 2, 6),
                    "county": CNAME[county], "method": "endpoint average", "confidence": "low-gap-endpoint-average",
                    "range_pm": round(abs(tp[1] - fp[1]), 3), "mid_pm": round((fp[1] + tp[1]) / 2, 3)}
    if "lat" in pl:
        pl["county"] = CNAME.get(county, pl.get("county"))
    return pl


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf")
    ap.add_argument("--out", default=HERE)
    ap.add_argument("--shn-cache", default=os.path.join(ROOT, "data", "raw", "caltrans", "shn_postmiles_d11.json"))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    recs, pages = parse(a.pdf)
    idx = load_shn(a.shn_cache)

    out, stats = [], collections.Counter()
    by_year, by_county, by_route, by_act = collections.Counter(), collections.Counter(), collections.Counter(), collections.Counter()
    placed_conf, unplaced = collections.Counter(), collections.Counter()
    wo_dates = collections.defaultdict(set)
    fails = []
    seq = collections.Counter()
    for r in recs:
        m = re.fullmatch(r"11-([A-Z]+)-(\d+)([A-Z]?)", r["unit"].strip())
        if not m:
            fails.append({"why": "IMMS unit id not parsed", "wo": r["wo"], "unit": r["unit"]}); continue
        county_cd, route, suffix = m.group(1), int(m.group(2)), m.group(3)
        if not re.fullmatch(r"\d\d/\d\d/\d{4}", r["date"]):
            fails.append({"why": "bad charge date", "wo": r["wo"], "date": r["date"]}); continue
        date = r["date"]
        year = int(date[6:])
        fp, tp = pm(r["frm"]), pm(r["to"])
        pl = place(idx, county_cd, route, fp, tp)
        c = r["comments"].upper()
        flags = {
            "maintenance_or_yard_flag": "Y" if MAINT.search(c) else "",
            "no_spray_flag": "Y" if NOSPRAY.search(c) else "",
            "product_named_in_comment": "Y" if any(p in c for p in PRODUCTS) else "",
            "quantity_in_comment": "Y" if QTY.search(c) else "",
            "contractor_mentioned": "Y" if "CONTRACTOR" in c else "",
        }
        wo_dates[r["wo"]].add(date)
        seq[(r["wo"], date)] += 1
        row_id = f"cpra:caltrans-d11:{r['wo']}:{date[6:]}{date[:2]}{date[3:5]}:{seq[(r['wo'], date)]}"
        county = CNAME.get(county_cd, county_cd)
        placed = pl.get("lat") is not None
        if placed and (fp[1] is None) != (tp[1] is None):
            pl["confidence"] = "low-one-end-only"   # placed at the one printed end, not a range midpoint
            stats["rows placed at the one printed postmile end"] += 1
        out.append([row_id, SOURCE, r["wo"], r["resp"], r["activity"], r["desc"], r["unit"], county_cd, route, suffix,
                    r["frm"].strip(), r["to"].strip(), fp[0], fmt_pm(fp[1]), tp[0], fmt_pm(tp[1]), date, year,
                    pl.get("lat", "") if placed else "", pl.get("lon", "") if placed else "", county,
                    pl.get("mid_pm", ""), pl.get("range_pm", ""), pl.get("method", ""),
                    pl.get("confidence") or "unplaced", "" if placed else pl.get("reason", ""),
                    flags["maintenance_or_yard_flag"], flags["no_spray_flag"], flags["product_named_in_comment"],
                    flags["quantity_in_comment"], flags["contractor_mentioned"], r["page"]])
        by_year[year] += 1; by_county[county] += 1; by_route[f"{county_cd}-{route}"] += 1; by_act[r["activity"]] += 1
        if placed:
            placed_conf[pl["confidence"]] += 1
        else:
            unplaced[pl.get("reason", "?")] += 1
        for k, v in flags.items():
            if v:
                stats[k] += 1
        if fp[1] is None or tp[1] is None:
            stats["rows missing a numeric postmile at one or both ends"] += 1
        if fp[1] is not None and tp[1] is not None:
            stats["rows with route and both postmiles"] += 1

    hdr = ["row_id", "source", "work_order", "responsibility_unit", "activity", "activity_description", "imms_unit_id",
           "county_code", "route", "imms_unit_suffix", "from_pm_printed", "to_pm_printed", "from_pm_prefix", "from_pm",
           "to_pm_prefix", "to_pm", "charge_date", "year", "lat", "lon", "county", "mid_pm", "range_pm", "place_method",
           "placement_confidence", "unplaced_reason", "maintenance_or_yard_flag", "no_spray_flag",
           "product_named_in_comment", "quantity_in_comment", "contractor_mentioned", "source_page"]
    with io.open(os.path.join(a.out, "caltrans-d11-work-orders-2020-2026.csv"), "w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(hdr); w.writerows(out)
    with io.open(os.path.join(a.out, "caltrans-d11-operator.csv"), "w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["operator_id", "name", "entity_type", "county", "agent"])
        w.writerow(["CALTRANS-D11", "CALTRANS DISTRICT 11", "State agency", "", ""])

    multi = {k: v for k, v in wo_dates.items() if len(v) > 1}
    dates = sorted(o[16][6:] + "-" + o[16][:2] + "-" + o[16][3:5] for o in out)
    summary = {
        "source_pdf_pages": pages,
        "rows_parsed": len(recs), "rows_written": len(out), "parse_failures": fails,
        "distinct_work_orders": len(wo_dates),
        "work_orders_on_more_than_one_charge_date": len(multi),
        "rows_in_multi_date_work_orders": sum(1 for o in out if o[2] in multi),
        "charge_date_range": [dates[0], dates[-1]] if dates else [],
        "rows_by_year": dict(sorted(by_year.items())),
        "rows_by_county": dict(by_county.most_common()),
        "rows_by_route": dict(by_route.most_common()),
        "rows_by_activity": dict(by_act.most_common()),
        "comment_flags": dict(stats),
        "placed_rows": sum(placed_conf.values()), "unplaced_rows": sum(unplaced.values()),
        "placed_by_confidence": dict(placed_conf.most_common()), "unplaced_reasons": dict(unplaced.most_common()),
        "notes": [
            "Work-order daily rows, not applications: the report has no product or quantity columns.",
            "The Comments column is not written; only yes/no flags derived from it are kept.",
            "Maintenance, yard and no-spray rows are flagged, not removed.",
        ],
    }
    json.dump(summary, open(os.path.join(a.out, "normalize_summary.json"), "w"), indent=1)
    print(len(out), "rows written")


if __name__ == "__main__":
    main()
