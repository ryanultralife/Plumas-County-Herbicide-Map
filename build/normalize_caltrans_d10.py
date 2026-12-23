#!/usr/bin/env python3
"""Caltrans District 10 IMMS work order list, Stanislaus County SR-99 landscape chemical control (R056700-120426).

Source: "IMMS Work Order - Work Order List" report, report date 12/13/2026, 12 pages, 295 work orders,
all responsibility unit 102635, activity E12040 (chemical control landscape), IMMS unit 10-STA-099.
Released with caltrans-d10.csv, which is the county / route / postmile table sent with the 2026-12-07
clarification reply (byte-identical to records-requests/outbox/caltrans-postmile-tables/caltrans-d10.csv),
not an application record.

The report has no date column and no product or product-quantity columns: "Prod Quant" is the work
order's production in acres and "2nd Prod" is in shoulder miles. Product names appear only sometimes
inside the free-text Comments column. The work date is written inside the comment. The comment text
is read only to take that date and to set yes/no flags; it is never written, because it names crew
members.

Dates: the numeric date in the comment (MM/DD/YYYY, MM/DD/YY, or MM-DD-YYYY). Typing errors in the
year (222, 223, 224, 225, 226, 20023, 20204, 2027) are corrected only when the corrected year agrees
with the month/day, the month named in the comment and the dates of the neighbouring work orders in
the list; the correction is recorded in date_note. A row with a month and day but no year takes the
year of its neighbours only when both neighbours are in the same month and year. Rows with no date
stay undated.

Placement reuses the District 3 postmile functions on Caltrans' public SHN_Postmiles layer for
District 10 (cached, git-ignored), at the midpoint of the printed postmile range. Nothing is placed
from text.

These are work-order activity rows, not applications: no product amount is reported, so no
applications-schema file is written (same treatment as District 11, ../caltrans-d11).

Usage (from the repo root):
    python build/normalize_caltrans_d10.py <path-to-vegcon pdf> [--out DIR] [--shn-cache FILE]
Requires: pymupdf. No database access.
"""
import argparse, collections, csv, datetime, json, os, re, sys, time, urllib.parse, urllib.request

try:
    import pymupdf as fitz
except ImportError:
    import fitz

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HERE = os.path.join(ROOT, "data", "incoming", "2026-12", "caltrans-d10")
sys.path.insert(0, os.path.join(ROOT, "build"))
import normalize_caltrans_d3 as d3
import normalize_caltrans_d11 as d11

SOURCE = "cpra-caltrans-d10"
SHN_URL = d11.SHN_URL
X = [46.0, 83.6, 116.8, 150.9, 205.9, 255.5, 305.1, 336.1, 367.0, 395.3, 424.1, 447.5, 474.0, 737.0]
MONTHS = {"JANUARY": 1, "FEBRUARY": 2, "MARCH": 3, "APRIL": 4, "MAY": 5, "JUNE": 6, "JULY": 7, "AUGUST": 8,
          "SEPTEMBER": 9, "OCTOBER": 10, "NOVEMBER": 11, "DECEMBER": 12}
DATE = re.compile(r"\b(\d{1,2})[/-](\d{1,2})[/-](\d{2,5})\b")
PRODUCTS = d11.PRODUCTS + ["PENDULUM", "SPEEDZONE", "SPEED ZONE", "PORTFOLIO", "SUPERSPREAD", "SUPER SPREAD"]
MAINT = re.compile(r"INVENTORY|MAINTENANCE|CALIBRAT|NO SPRAY|SHOP", re.I)


def parse(pdf):
    doc = fitz.open(pdf)
    recs = []
    for pi, p in enumerate(doc):
        ws = p.get_text("words")
        hb = sorted(set(round(dr["rect"].y0, 1) for dr in p.get_drawings()
                        if dr["rect"].height < 0.8 and dr["rect"].width > 50))
        for a, b in zip(hb, hb[1:]):
            cols = collections.defaultdict(list)
            for w in ws:
                ym = (w[1] + w[3]) / 2
                if a < ym < b:
                    for i in range(len(X) - 1):
                        if X[i] - 1 <= w[0] < X[i + 1]:
                            cols[i].append((round(w[1], 1), w[0], w[4]))
            c = {i: " ".join(t for _, _, t in sorted(v)) for i, v in cols.items()}
            if re.fullmatch(r"\d{7}", c.get(0, "")):
                c["page"] = pi + 1
                recs.append(c)
    return recs, len(doc)


def pm(s):
    t = (s or "").split()
    if not t:
        return "", None
    pre = d3.PFX.get(t[0], "?")
    num = "".join(t[1:]).replace(" ", "")
    try:
        return pre, float(num)
    except ValueError:
        return pre, None


def fmt(v):
    return "" if v is None else ("%g" % v)


def raw_dates(comment):
    return [(int(m), int(d), y) for m, d, y in DATE.findall(comment or "")]


def valid(m, d, y):
    try:
        datetime.date(y, m, d)
        return 2020 <= y <= 2026
    except ValueError:
        return False


def resolve_dates(recs):
    """-> list of (iso_date or '', note)"""
    prelim = []
    for r in recs:
        ds = raw_dates(r.get(12, ""))
        # two-digit years (12/03/20) are read as 20YY
        good = sorted(set((m, d, int(y) if len(y) == 4 else 2000 + int(y)) for m, d, y in ds
                          if len(y) in (2, 4) and valid(m, d, int(y) if len(y) == 4 else 2000 + int(y))))
        if len(good) == 1:
            m, d, y = good[0]
            prelim.append((datetime.date(y, m, d), "as printed" if len(ds[0][2]) == 4 else "as printed"))
        elif len(good) > 1:
            prelim.append((None, "conflicting dates in comment"))
        else:
            prelim.append((None, "pending"))
    out = []
    for i, r in enumerate(recs):
        dt, note = prelim[i]
        if dt is not None:
            out.append((dt.isoformat(), ""))
            continue
        if note != "pending":
            out.append(("", note))
            continue
        nb = [prelim[j][0] for j in (i - 1, i + 1) if 0 <= j < len(recs) and prelim[j][0]]
        ds = raw_dates(r.get(12, ""))
        c = (r.get(12, "") or "").upper()
        named = [v for k, v in MONTHS.items() if k in c]
        if ds:
            m, d, y = ds[0]
            cands = set()
            if len(y) == 2:
                cands.add(2000 + int(y))
            elif len(y) == 3 and y.startswith("2"):
                cands.add(2020 + int(y[2]))
            elif len(y) == 5:
                for k in range(5):
                    cands.add(int(y[:k] + y[k + 1:]))
            elif len(y) == 4:
                cands.add(int(y) - 3)  # single mistyped digit, e.g. 2027 -> 2024
            ok = []
            for cy in cands:
                if not valid(m, d, cy):
                    continue
                if named and m not in named:
                    continue
                if nb and not all(abs((datetime.date(cy, m, d) - n).days) <= 45 for n in nb):
                    continue
                if not nb:
                    continue
                ok.append(cy)
            if len(ok) == 1:
                out.append((datetime.date(ok[0], m, d).isoformat(),
                            f"year printed {y}; read as {ok[0]} (agrees with month named and neighbouring work orders)"))
                continue
            out.append(("", f"date printed {m}/{d}/{y} not readable as a valid date"))
            continue
        md = re.search(r"\b(" + "|".join(MONTHS) + r")\.?\s*-?\s*(\d{1,2})\b", c)
        if md and len(nb) == 2 and nb[0].year == nb[1].year and nb[0].month == nb[1].month == MONTHS[md.group(1)]:
            try:
                dt = datetime.date(nb[0].year, MONTHS[md.group(1)], int(md.group(2)))
                out.append((dt.isoformat(), f"month and day written, no year; year {nb[0].year} from neighbouring work orders"))
                continue
            except ValueError:
                pass
        out.append(("", "no date in the record"))
    return out


def load_shn(cache):
    if not os.path.exists(cache):
        os.makedirs(os.path.dirname(cache) or ".", exist_ok=True)
        q = urllib.parse.urlencode({"where": "District=10", "outFields": "*", "returnGeometry": "true",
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
            sys.exit("could not fetch SHN_Postmiles for District 10")
    d = json.load(open(cache))
    idx = collections.defaultdict(list)
    for f in d["features"]:
        a, g = f["attributes"], f["geometry"]["paths"][0]
        indep = a["AlignCode"].lower().endswith("independent")
        idx[(a["County"], a["Route"], a["PMPrefix"])].append(
            {"b": a["bPM"], "e": a["ePM"], "indep": indep, "pts": [(p[1], p[0], p[2]) for p in g]})
    return idx


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf")
    ap.add_argument("--out", default=HERE)
    ap.add_argument("--shn-cache", default=os.path.join(ROOT, "data", "raw", "caltrans", "shn_postmiles_d10.json"))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    recs, pages = parse(a.pdf)
    idx = load_shn(a.shn_cache)
    dates = resolve_dates(recs)
    d3.CNAME.setdefault("STA", "Stanislaus"); d11.CNAME.setdefault("STA", "Stanislaus")
    out = []
    by_year, placed_conf, unplaced, flags_c, date_notes = (collections.Counter() for _ in range(5))
    acres = 0.0
    for r, (dt, note) in zip(recs, dates):
        m = re.fullmatch(r"10-([A-Z]+)-(\d+)([A-Z]?)", (r.get(4) or "").strip())
        county_cd, route, suffix = m.group(1), int(m.group(2)), m.group(3)
        fp, tp = pm(r.get(6)), pm(r.get(7))
        pl = d11.place(idx, county_cd, route, fp, tp)
        placed = pl.get("lat") is not None
        c = (r.get(12) or "").upper()
        fl = {"maintenance_or_inventory_flag": "Y" if MAINT.search(c) else "",
              "product_named_in_comment": "Y" if any(p in c for p in PRODUCTS) else ""}
        for k, v in fl.items():
            if v:
                flags_c[k] += 1
        year = int(dt[:4]) if dt else ""
        by_year[year or "undated"] += 1
        if note:
            date_notes[note.split(";")[0].split(" (")[0] if not note.startswith("year printed") else "year corrected"] += 1
        try:
            acres += float(r.get(8) or 0)
        except ValueError:
            pass
        out.append([f"cpra:caltrans-d10:{r[0]}", SOURCE, r[0], r.get(1, ""), r.get(2, ""), r.get(3, ""), r.get(4, ""),
                    county_cd, route, suffix, r.get(6, ""), r.get(7, ""), fp[0], fmt(fp[1]), tp[0], fmt(tp[1]),
                    dt, year, note, r.get(8, ""), r.get(9, ""), r.get(10, ""), r.get(11, ""),
                    pl.get("lat", "") if placed else "", pl.get("lon", "") if placed else "", "Stanislaus",
                    pl.get("mid_pm", ""), pl.get("range_pm", ""), pl.get("method", ""),
                    pl.get("confidence") or "unplaced", "" if placed else pl.get("reason", ""),
                    fl["maintenance_or_inventory_flag"], fl["product_named_in_comment"], r["page"]])
        (placed_conf if placed else unplaced)[pl.get("confidence") if placed else pl.get("reason", "?")] += 1
    hdr = ["row_id", "source", "work_order", "responsibility_unit", "activity", "activity_description", "imms_unit_id",
           "county_code", "route", "imms_unit_suffix", "from_pm_printed", "to_pm_printed", "from_pm_prefix", "from_pm",
           "to_pm_prefix", "to_pm", "work_date", "year", "date_note", "production_qty", "production_uom",
           "second_production_qty", "second_production_uom", "lat", "lon", "county", "mid_pm", "range_pm",
           "place_method", "placement_confidence", "unplaced_reason", "maintenance_or_inventory_flag",
           "product_named_in_comment", "source_page"]
    with open(os.path.join(a.out, "caltrans-d10-work-orders-2020-2026.csv"), "w", encoding="utf-8", newline="\n") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(hdr); w.writerows(out)
    dts = sorted(o[16] for o in out if o[16])
    summary = {
        "source_pdf_pages": pages, "rows_parsed": len(recs), "rows_written": len(out),
        "distinct_work_orders": len(set(r[0] for r in recs)),
        "work_date_range": [dts[0], dts[-1]] if dts else [],
        "rows_by_year": {str(k): v for k, v in sorted(by_year.items(), key=lambda kv: str(kv[0]))},
        "date_notes": dict(date_notes),
        "production_acres_total": round(acres, 1),
        "flags": dict(flags_c),
        "placed_rows": sum(placed_conf.values()), "unplaced_rows": sum(unplaced.values()),
        "placed_by_confidence": dict(placed_conf.most_common()), "unplaced_reasons": dict(unplaced.most_common()),
        "notes": [
            "Work-order activity rows, not applications: the report has no product or product-quantity columns.",
            "The Comments column is not written; only the work date and yes/no flags derived from it are kept.",
        ],
    }
    json.dump(summary, open(os.path.join(a.out, "normalize_summary.json"), "w"), indent=1)
    print(json.dumps(summary))


if __name__ == "__main__":
    main()
