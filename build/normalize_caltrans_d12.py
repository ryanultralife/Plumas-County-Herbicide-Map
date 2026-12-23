#!/usr/bin/env python3
"""Normalize Caltrans District 12's chemical-usage work-order report (public-records response
R056701-120426, work order dates 2020-01-01 to 2026-12-15) to public.applications staging rows.

Input: the PDF Caltrans produced ("Chemical Usage Report", Oracle BI Publisher, 390 pages, run
12/17/2026, Resp. District 12, Orange County). Same report layout as the District 3 release
(R056711), printed on a narrower page: each work order has one roadway (district-county-route),
a from/to postmile, an EFIS activity code, free-text comments, treated acres, and one or more
product lines (part number, product, amount in ounces, pounds of active ingredient as calculated
by Caltrans).

This script is build/normalize_caltrans_d3.py with the District 12 page geometry (column borders),
the District 12 postmile layer and file names; parsing, placement and amount rules are unchanged:
  - Caltrans' SHN_Postmiles layer for District 12, point at the midpoint of the postmile range;
    nothing is placed from free text. District 12 fallbacks (place_d12): retry other postmile
    prefixes when the printed one does not resolve and all candidates agree within 0.25 mi
    (low-prefix-mismatch); endpoint average across a layer gap (low-gap-endpoint-average).
  - `amount` = the pounds of active ingredient Caltrans reports, only for products with a
    registered active ingredient; adjuvants keep amount blank.
  - The free-text comments are NOT copied anywhere (they name staff).
Differences from District 3:
  - loc_quality (the sidecar placement confidence, blank when unplaced) is written as the last
    column of the applications CSV, so rows are inserted complete.
  - part_ai_map.csv is this folder's own copy: the District 3 map plus the District 12 parts it
    lacked, matched on the product name as printed in CDPR PUR product names already loaded.

Outputs (default: data/incoming/2026-12/caltrans-d12/)
  caltrans-d12-2020-2026.csv            applications staging rows (+ loc_quality)
  caltrans-d12-placement.csv            per-row sidecar
  caltrans-d12-operator.csv             one operator_names row for owner CALTRANS-D12
  normalize_summary.json               counts, parse checks, placement stats

Usage: python build/normalize_caltrans_d12.py <path-to-CPRA-pdf> [--out DIR] [--shn-cache FILE]
Requires: pymupdf. One HTTPS request to caltrans-gis.dot.ca.gov on first run. No database access.
"""
import sys, os, re, csv, json, math, time, bisect, collections, argparse, urllib.request, urllib.parse

try:
    import pymupdf as fitz
except ImportError:  # older installs
    import fitz
fitz.TOOLS.mupdf_display_errors(False)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HERE = os.path.join(ROOT, "data", "incoming", "2026-12", "caltrans-d12")
sys.path.insert(0, os.path.join(ROOT, "scraper"))
sys.path.insert(0, os.path.join(ROOT, "build"))
from ingest_pur_statewide import COLS

SOURCE = "cpra-caltrans-d12"
OWNER = "CALTRANS-D12"
URL = "https://caltrans-gis.dot.ca.gov/arcgis/rest/services/CHhighway/SHN_Postmiles/FeatureServer/0"
PULLED = "2026-12-22"  # date the release was retrieved
CNAME = {"ORA": "Orange", "LA": "Los Angeles", "BUT": "Butte", "COL": "Colusa", "ED": "El Dorado", "GLE": "Glenn", "NEV": "Nevada", "PLA": "Placer",
         "SAC": "Sacramento", "SIE": "Sierra", "SUT": "Sutter", "YOL": "Yolo", "YUB": "Yuba"}
REGION = {"Orange": "southern-california", "Los Angeles": "southern-california", "Butte": "northern-sierra", "Sierra": "northern-sierra", "Yuba": "northern-sierra",
          "Glenn": "shasta-cascade", "Colusa": "sacramento-valley", "Sutter": "sacramento-valley",
          "Sacramento": "sacramento-valley", "Yolo": "sacramento-valley", "Nevada": "central-sierra",
          "Placer": "central-sierra", "El Dorado": "central-sierra"}
PFX = {"PM": "", "RPM": "R", "MPM": "M", "LPM": "L", "TPM": "T", "DPM": "D", "CPM": "C"}

# ----------------------------------------------------------------------------- PDF grid parse
COLS_X = [71.8, 102.7, 135.9, 173.5, 236.9, 267.9, 298.9, 334.3, 372.3, 423.7, 781.6, 826.4, 856.0, 905.2,
          951.7, 1069.4, 1095.9, 1136.8]
CN = ["dist", "cost_center", "work_order", "road", "from_pm", "to_pm", "activity", "efis", "vegcon", "comments",
      "qty", "uom", "part", "wodate", "product", "oz", "lbs_ai"]
LEFT = CN[:12]
SCALAR = ("dist", "cost_center", "work_order", "road", "activity", "efis", "vegcon", "qty", "uom")
TABLE_BOT = 1500.0


def colidx(cx):
    for i in range(len(COLS_X) - 1):
        if COLS_X[i] - 0.5 <= cx < COLS_X[i + 1]:
            return i
    return None


def grid_cells(doc):
    """Split every page into row cells using the drawn horizontal borders. A border that is
    painted over on the left (continuation of a work order's product list) is treated as a
    product-column-only border."""
    rows = []
    for pi, p in enumerate(doc):
        draws = p.get_drawings()
        vt = [x["rect"].y0 for x in draws if (x["rect"].x1 - x["rect"].x0) < 0.8 and (x["rect"].y1 - x["rect"].y0) > 300]
        ttop = min(vt) if vt else 195.0
        zoom = 4
        pix = p.get_pixmap(matrix=fitz.Matrix(zoom, zoom), colorspace=fitz.csGRAY)
        W, H, S = pix.width, pix.height, pix.samples

        def dark_frac(xa, xb, y):
            best = 0.0
            for yy in range(max(int((y - 0.4) * zoom), 0), min(int((y + 0.9) * zoom), H)):
                row = S[yy * W + int(xa * zoom): yy * W + int(xb * zoom)]
                best = max(best, sum(1 for v in row if v < 215) / max(1, len(row)))
            return best
        hb = []
        for x in draws:
            r = x["rect"]
            col = x.get("fill") or x.get("color")
            if (r.y1 - r.y0) < 0.8 and col and col[0] < 0.7 and (r.x1 - r.x0) > 50 and ttop + 2 < r.y0 < TABLE_BOT + 5:
                x0 = round(r.x0, 1)
                if x0 < 800 and dark_frac(r.x0 + 2, 800, r.y0) < 0.5:
                    x0 = 803.0
                hb.append((round(r.y0, 1), x0))
        hb.sort()
        merged = []
        for y, x0 in hb:
            if merged and abs(merged[-1][0] - y) < 0.6:
                merged[-1][1] = min(merged[-1][1], x0)
            else:
                merged.append([y, x0])
        if not merged or merged[0][0] > ttop + 3:
            merged.insert(0, [ttop, None])
        ys = [m[0] for m in merged]

        def kind(x0):
            if x0 is None: return "page_top"
            if x0 < 120: return "cost_center"
            if x0 < 600: return "work_order"
            if x0 < 900: return "product"
            return "qty"
        prs = [{"page": pi, "top": merged[i][0], "bot": merged[i + 1][0], "top_kind": kind(merged[i][1]),
                "cols": collections.defaultdict(list)} for i in range(len(merged) - 1)]
        for w in p.get_text("words"):
            ym = (w[1] + w[3]) / 2
            if w[1] < ttop + 1 or w[3] > TABLE_BOT:
                continue
            ci = colidx((w[0] + w[2]) / 2)
            if ci is None:
                continue
            j = bisect.bisect_right(ys, ym) - 1
            if 0 <= j < len(prs) and ym < prs[j]["bot"]:
                prs[j]["cols"][CN[ci]].append((round(w[1], 1), round(w[0], 1), w[4]))
        for r in prs:
            r["cols"] = {k: sorted(v) for k, v in r["cols"].items()}
        rows.extend(prs)
    return rows


def words(r, k):
    return [x[2] for x in r["cols"].get(k, [])]


def has_prod(r):
    return bool(words(r, "part") or words(r, "product") or words(r, "oz") or words(r, "lbs_ai"))


def assemble(cells, stats):
    wos, cur, cc = [], None, None
    for r in cells:
        if words(r, "cost_center") == ["Resp."] or not r["cols"]:
            continue  # repeated column header
        c = words(r, "cost_center")
        if c:
            cc = c[-1]
        wo = words(r, "work_order")
        if wo or words(r, "road"):
            if cur is not None and wo and wo == cur["wo"]:
                cur["segs"].append(r); stats["work order reprinted at page top"] += 1
                continue
            cur = {"wo": wo, "cost_center": cc, "segs": [r], "prods": []}
            wos.append(cur)
            continue
        if cur is None:
            stats["orphan cell"] += 1
            continue
        if r["top_kind"] == "qty":
            if cur["prods"]:
                cur["prods"][-1]["cells"].append(r)
            else:
                cur["segs"].append(r)
            stats["extra quantity sub-row"] += 1
            continue
        if has_prod(r):
            cur["prods"].append({"cells": [r]})
        else:
            cur["segs"].append(r); stats["continuation fragment"] += 1
    return wos


def toks(cells, col):
    return sorted((c["page"], y, x, t) for c in cells for (y, x, t) in c["cols"].get(col, []))


def lines(tl, col):
    if col in SCALAR:
        out = []
        for tk in tl:
            if tk[3] not in out:
                out.append(tk[3])
        return [" ".join(out)] if out else []
    seen, byline = set(), []
    for pg, y, x, t in tl:
        if (pg, y, x, t) not in seen:
            seen.add((pg, y, x, t)); byline.append((pg, y, x, t))
    res = []
    for pg, y, x, t in sorted(byline):
        if res and res[-1][0] == pg and abs(res[-1][1] - y) < 2.5:
            res[-1][2].append((x, t))
        else:
            res.append([pg, y, [(x, t)]])
    out = []
    for pg, y, xs in res:
        txt = " ".join(t for x, t in sorted(xs))
        if txt not in out:
            out.append(txt)
    return out


def build_rows(wos):
    out = []
    for w in wos:
        segs = w["segs"]
        allc = segs + [c for p in w["prods"] for c in p["cells"]]
        wo = {"cost_center": w["cost_center"]}
        for col in LEFT:
            wo[col] = lines(toks(allc if col in ("from_pm", "to_pm") else segs, col), col)
        cl = [("seg", i, s) for i, s in enumerate(segs)] + [("prod", None, c) for p in w["prods"] for c in p["cells"]]
        cl.sort(key=lambda t: (t[2]["page"], t[2]["top"]))
        groups = []
        for kind, i, c in cl:
            if c["cols"].get("part"):
                groups.append([c])
            elif groups:
                groups[-1].append(c)
            elif c["cols"].get("oz"):
                groups.append([c])
        prods = []
        for g in groups:
            qs = []
            for c in g:
                ozs, lbs, used = c["cols"].get("oz", []), c["cols"].get("lbs_ai", []), set()
                for (y, x, t) in ozs:
                    best = None
                    for j, (y2, x2, t2) in enumerate(lbs):
                        if j not in used and (best is None or abs(y2 - y) < abs(lbs[best][0] - y)):
                            best = j
                    lv = None
                    if best is not None and abs(lbs[best][0] - y) < 2.5:
                        used.add(best); lv = lbs[best][2]
                    qs.append({"oz": t, "lbs_ai": lv})
                qs += [{"oz": None, "lbs_ai": t2} for j, (y2, x2, t2) in enumerate(lbs) if j not in used]
            prods.append({"part": lines(toks(g, "part"), "part"), "wodate": lines(toks(g, "wodate"), "wodate"),
                          "product": lines(toks(g, "product"), "product"), "quantities": qs})
        wo["products"] = prods
        out.append(wo)
    return out


def num(s):
    if s is None:
        return None
    s = str(s).replace(",", "").strip()
    try:
        return float(s)
    except ValueError:
        return None

# ----------------------------------------------------------------------------- postmiles
def parse_pm(lines_):
    """['PM', '21.54'] / ['RPM . 115'] -> (prefix, value) ; (None, None) when no number."""
    toks_ = " ".join(lines_ or []).split()
    pre, rest = "", []
    for t in toks_:
        if t in PFX:
            pre = PFX[t]
        else:
            rest.append(t)
    s = "".join(rest)
    if not re.fullmatch(r"\d*\.?\d*", s) or s in ("", "."):
        return pre, None
    return pre, float(s)


def road_parts(road):
    m = re.fullmatch(r"(\d\d)-([A-Z/]+)-(\d+)([A-Z]?)", road.strip())
    if not m:
        return None
    return m.group(2).split("/"), int(m.group(3)), m.group(4)


def load_shn(cache):
    if not os.path.exists(cache):
        os.makedirs(os.path.dirname(cache), exist_ok=True)
        q = urllib.parse.urlencode({"where": "District=12", "outFields": "*", "returnGeometry": "true",
                                    "returnM": "true", "outSR": "4326", "f": "json"})
        for attempt in range(5):
            try:
                req = urllib.request.Request(URL + "/query?" + q, headers={"User-Agent": "SprayMap transparency project"})
                data = urllib.request.urlopen(req, timeout=120).read()
                if b'"features"' in data:
                    open(cache, "wb").write(data)
                    break
            except Exception as e:  # network hiccup: back off and retry (one request total on success)
                print("SHN fetch retry:", e, file=sys.stderr)
            time.sleep(5 * (attempt + 1))
        else:
            sys.exit("could not fetch SHN_Postmiles for District 12")
    d = json.load(open(cache))
    idx = collections.defaultdict(list)   # (county, route, prefix) -> [segment]
    for f in d["features"]:
        a, g = f["attributes"], f["geometry"]["paths"][0]
        indep = a["AlignCode"].lower().endswith("independent")
        idx[(a["County"], a["Route"], a["PMPrefix"])].append(
            {"b": a["bPM"], "e": a["ePM"], "indep": indep, "pts": [(p[1], p[0], p[2]) for p in g]})
    return idx


def interp(seg, pm):
    pts = seg["pts"]
    for (la0, lo0, m0), (la1, lo1, m1) in zip(pts, pts[1:]):
        lo_, hi_ = min(m0, m1), max(m0, m1)
        if lo_ - 1e-6 <= pm <= hi_ + 1e-6:
            t = 0.0 if m1 == m0 else (pm - m0) / (m1 - m0)
            return la0 + t * (la1 - la0), lo0 + t * (lo1 - lo0)
    return None


def point_at(idx, county, route, prefix, pm, snap=0.1):
    """-> (lat, lon, note) or None. note: '' exact, 'snapped' (within `snap` mi of a segment end)."""
    allsegs = idx.get((county, route, prefix), [])
    main = [s for s in allsegs if not s["indep"]]
    cover = lambda ss: [s for s in ss if s["b"] - 1e-6 <= pm <= s["e"] + 1e-6]
    hit = cover(main) or cover(allsegs)   # independent alignments only where the main carriageways have no coverage
    note = ""
    if not hit:
        near = [(min(abs(pm - s["b"]), abs(pm - s["e"])), s) for s in allsegs]
        near = [n for n in near if n[0] <= snap]
        if not near:
            return None
        dmin = min(n[0] for n in near)
        hit = [n[1] for n in near if n[0] == dmin]
        pm = min([hit[0]["b"], hit[0]["e"]], key=lambda v: abs(v - pm))
        note = "snapped"
    ps = [p for p in (interp(s, pm) for s in hit) if p]
    if not ps:
        return None
    return sum(p[0] for p in ps) / len(ps), sum(p[1] for p in ps) / len(ps), note


def haversine_mi(a, b):
    r = 3958.8
    p1, p2 = math.radians(a[0]), math.radians(b[0])
    dp, dl = p2 - p1, math.radians(b[1] - a[1])
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(h))


def place(idx, road, fp, tp):
    """-> dict(lat, lon, county, method, confidence, range_mi, mid_pm, note) or dict(reason=...)"""
    rp = road_parts(road)
    if not rp:
        return {"reason": "road not parsed"}
    counties, route, _ = rp
    (pf, vf), (pt, vt) = fp, tp
    if vf is None and vt is None:
        return {"reason": "no postmile (yard / park-and-ride / rest area)", "county": CNAME.get(counties[0])}
    if vf is None or vt is None:
        # one end only: use the one printed end (a point, not a range)
        pf, vf = (pt, vt) if vf is None else (pf, vf)
        pt, vt = pf, vf
    lo, hi = sorted([vf, vt])
    best = None
    for c in counties:
        # same prefix both ends -> interpolate the midpoint PM; else average the two end points
        if pf == pt:
            mid = (vf + vt) / 2
            r = point_at(idx, c, route, pf, mid)
            exact = r is not None and r[2] == ""
            ends = [point_at(idx, c, route, pf, v) for v in (vf, vt)]
            rec = (r, "midpoint", mid, ends)
        else:
            e1, e2 = point_at(idx, c, route, pf, vf), point_at(idx, c, route, pt, vt)
            r = None
            if e1 and e2:
                r = ((e1[0] + e2[0]) / 2, (e1[1] + e2[1]) / 2, "mixed prefix")
            rec = (r, "endpoint average", (vf + vt) / 2, [e1, e2])
            exact = r is not None
        if r is not None and (best is None or (exact and not best[3])):
            best = (c, rec, len(counties) > 1, exact)
            if exact:
                break
    if best is None:
        return {"reason": "postmile not found on Caltrans SHN layer", "county": CNAME.get(counties[0])}
    c, (r, meth, mid, ends), multi, _ = best
    rng = None
    if ends and all(ends):
        rng = haversine_mi(ends[0][:2], ends[1][:2])  # straight-line; fine for a label
    rng_pm = hi - lo
    conf = "approx-segment-midpoint"
    if r[2]:
        conf = "low-" + r[2].replace(" ", "-")
    if rng_pm > 5:
        conf = "low-long-range-midpoint"
    elif multi:
        conf = conf + "+county-ambiguous" if conf == "approx-segment-midpoint" else conf
    return {"lat": round(r[0], 6), "lon": round(r[1], 6), "county": CNAME[c], "method": meth, "confidence": conf,
            "range_pm": round(rng_pm, 3), "mid_pm": round(mid, 3), "note": r[2], "multi_county_road": multi}

def place_d12(idx, road, fp, tp):
    """District 3 placement first. When the printed prefixes do not resolve on the layer, retry with
    every prefix the route carries in District 12: if both printed ends are found and all candidate
    placements agree within 0.25 mi, place at their average and label it low-prefix-mismatch (the
    printed prefix is not the layer's). Otherwise, when the same-prefix midpoint falls in a gap of the
    layer but both ends are on it, use the average of the two end points (low-gap-endpoint-average,
    as for District 11). Still nothing -> unplaced."""
    pl = place(idx, road, fp, tp)
    if "lat" in pl or not pl.get("reason", "").startswith("postmile not"):
        return pl
    rp = road_parts(road)
    if not rp:
        return pl
    counties, route, _ = rp
    (pf, vf), (pt, vt) = fp, tp
    if vf is None:
        pf, vf = pt, vt
    if vt is None:
        pt, vt = pf, vf
    prefs = sorted(set(k[2] for k in idx if k[1] == route))
    for c in counties:
        hits = []
        for p1 in prefs:
            for p2 in prefs:
                a, b = point_at(idx, c, route, p1, vf), point_at(idx, c, route, p2, vt)
                if a and b:
                    hits.append(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2))
        if hits:
            spread = max(haversine_mi(x, y) for x in hits for y in hits)
            if spread <= 0.25:
                lat = sum(h[0] for h in hits) / len(hits); lon = sum(h[1] for h in hits) / len(hits)
                return {"lat": round(lat, 6), "lon": round(lon, 6), "county": CNAME[c],
                        "method": "endpoint average, prefix retried", "confidence": "low-prefix-mismatch",
                        "range_pm": round(abs(vt - vf), 3), "mid_pm": round((vf + vt) / 2, 3),
                        "note": "printed prefix not on layer"}
            return dict(pl, reason="postmile prefix ambiguous on Caltrans SHN layer")
    if pf == pt:
        for c in counties:
            e1, e2 = point_at(idx, c, route, pf, vf), point_at(idx, c, route, pt, vt)
            if e1 and e2:
                return {"lat": round((e1[0] + e2[0]) / 2, 6), "lon": round((e1[1] + e2[1]) / 2, 6),
                        "county": CNAME[c], "method": "endpoint average", "confidence": "low-gap-endpoint-average",
                        "range_pm": round(abs(vt - vf), 3), "mid_pm": round((vf + vt) / 2, 3)}
    return pl


# ----------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf")
    ap.add_argument("--out", default=HERE)
    ap.add_argument("--shn-cache", default=os.path.join(ROOT, "data", "raw", "caltrans", "shn_postmiles_d12.json"))
    ap.add_argument("--parsed-cache", default=None, help="optional JSON path to cache the parsed work orders")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    amap = {r["part"]: r for r in csv.DictReader(open(os.path.join(HERE, "part_ai_map.csv"), encoding="utf-8"))}
    stats = collections.Counter()
    if a.parsed_cache and os.path.exists(a.parsed_cache):
        parsed = json.load(open(a.parsed_cache))
    else:
        doc = fitz.open(a.pdf)
        stats["pages"] = len(doc)
        parsed = build_rows(assemble(grid_cells(doc), stats))
        if a.parsed_cache:
            json.dump(parsed, open(a.parsed_cache, "w"))
    idx = load_shn(a.shn_cache)

    checks = collections.Counter()
    fails = []
    seen_wo = collections.Counter()
    line_no = collections.Counter()
    out_rows, side = [], []
    by_year, by_county, by_prod, by_act = collections.Counter(), collections.Counter(), collections.Counter(), collections.Counter()
    lbs_by_year = collections.Counter()
    placed_by_conf = collections.Counter(); unplaced_reason = collections.Counter()
    for w in parsed:
        wo = (w["work_order"] or [""])[0]
        road = (w["road"] or [""])[0]
        seen_wo[wo] += 1
        fp, tp = parse_pm(w["from_pm"]), parse_pm(w["to_pm"])
        pl = place_d12(idx, road, fp, tp)
        acres = num((w["qty"] or [None])[0]) if (w["uom"] or [""])[0] == "ACRE" else None  # EAOC/LAMI/EA/NONE are not acres
        act = (w["activity"] or [""])[0]
        if not wo or not road:
            fails.append({"why": "missing work order or road", "wo": wo, "road": road})
        if not w["products"]:
            checks["work orders with no product line (labor only)"] += 1
        first = True
        for p in w["products"]:
            part = (p["part"] or [""])[0]
            date = (p["wodate"] or [""])[0]
            if not re.fullmatch(r"\d\d/\d\d/\d{4}", date):
                fails.append({"why": "bad date", "wo": wo, "date": date}); continue
            pname = " ".join(p["product"])
            for q in p["quantities"]:
                stats["quantity rows"] += 1
                oz, lb = num(q["oz"]), num(q["lbs_ai"])
                if oz is None or lb is None:
                    fails.append({"why": "quantity row missing oz or lbs", "wo": wo, "part": part, "oz": q["oz"], "lbs": q["lbs_ai"]})
                m = amap.get(part)
                ai = (m["ai_primary"] if m else "") or ""
                prod_name = (m["product"] if m and m["product"] else re.sub(r"\s+", " ", pname)).strip()
                amount = round(lb, 6) if (ai and lb is not None) else None
                line_no[(wo, part)] += 1
                app_id = f"cpra:caltrans-d12:{wo}:{part}:{line_no[(wo, part)]}"
                county = pl.get("county") or CNAME.get((road_parts(road) or ([None],))[0][0])
                yr = int(date[6:])
                row = [app_id, SOURCE, REGION.get(county, ""), date, yr, pl.get("lat"), pl.get("lon"), county, "roadside",
                       OWNER, prod_name, ai, amount, "lbs" if amount is not None else None, "", act,
                       f"Caltrans work order {wo}", "completed", "", PULLED, acres if first else None]
                out_rows.append(row)
                first = False
                side.append([app_id, wo, road, w["cost_center"][0] if w["cost_center"] else "", " ".join(w["from_pm"] or []),
                             " ".join(w["to_pm"] or []), pl.get("mid_pm"), pl.get("range_pm"), pl.get("method"),
                             pl.get("confidence") or "unplaced", pl.get("reason") or pl.get("note") or "", part,
                             prod_name, q["oz"], "oz", q["lbs_ai"], "lbs", (m or {}).get("kind", "unmapped"),
                             " ".join(w["vegcon"] or []), " ".join(w["efis"] or []), (w["qty"] or [""])[0], (w["uom"] or [""])[0]])
                by_year[yr] += 1; by_county[county] += 1; by_prod[prod_name] += 1; by_act[act] += 1
                lbs_by_year[yr] += amount or 0.0
                if pl.get("lat") is not None:
                    placed_by_conf[pl["confidence"]] += 1
                else:
                    unplaced_reason[pl.get("reason", "?")] += 1
                if m is None:
                    checks["product line with part # not in part_ai_map.csv"] += 1
    # parse integrity checks
    checks["work orders"] = len(parsed)
    checks["duplicate work order numbers"] = sum(1 for v in seen_wo.values() if v > 1)
    checks["rows missing oz or lbs"] = sum(1 for f in fails if f["why"].startswith("quantity"))
    checks["acres mismatch (WO acres but UOM not ACRE)"] = sum(1 for w in parsed if (w["uom"] or [""])[0] not in ("ACRE", "EA"))
    # ratio check: reported lbs / ounces should be near constant per part
    ratios = collections.defaultdict(list)
    for r in side:
        o, l = num(r[13]), num(r[15])
        if o and l:
            ratios[r[11]].append(l / o)
    spread = {k: round(max(v) / min(v), 3) for k, v in ratios.items() if len(v) > 1 and max(v) / min(v) > 1.05}
    n_total = len(out_rows)
    placed = sum(placed_by_conf.values())
    summary = {
        "source_pdf_pages": stats.get("pages"), "work_orders": len(parsed), "product_quantity_rows": n_total,
        "rows_by_year": dict(sorted(by_year.items())), "rows_by_county": dict(by_county.most_common()),
        "lbs_ai_loaded_by_year": {k: round(v, 1) for k, v in sorted(lbs_by_year.items())},
        "rows_with_amount": sum(1 for r in out_rows if r[12] is not None),
        "lbs_ai_loaded_total": round(sum(r[12] or 0 for r in out_rows), 1),
        "lbs_ai_reported_by_caltrans_total": round(sum(num(r[15]) or 0 for r in side), 1),
        "top_products": by_prod.most_common(15), "activity_codes": dict(by_act.most_common()),
        "placed_rows": placed, "unplaced_rows": n_total - placed, "placement_rate": round(placed / n_total, 4),
        "placed_by_confidence": dict(placed_by_conf), "unplaced_reasons": dict(unplaced_reason),
        "parse_checks": dict(checks), "parse_stats": dict(stats), "parse_failures": fails[:25], "parse_failure_count": len(fails),
        "lbs_per_oz_spread_over_5pct": spread,
    }
    with open(os.path.join(a.out, "caltrans-d12-2020-2026.csv"), "w", encoding="utf-8", newline="") as f:
        wr = csv.writer(f, lineterminator="\n"); wr.writerow(list(COLS) + ["loc_quality"])
        lq = {r[0]: r[9] for r in side}
        wr.writerows([list(r) + ["" if lq.get(r[0]) == "unplaced" else lq.get(r[0], "")] for r in out_rows])
    with open(os.path.join(a.out, "caltrans-d12-placement.csv"), "w", encoding="utf-8", newline="") as f:
        wr = csv.writer(f, lineterminator="\n")
        wr.writerow(["app_id", "work_order", "roadway", "cost_center", "from_pm_printed", "to_pm_printed", "mid_pm", "range_pm",
                     "place_method", "confidence", "note_or_reason", "part_no", "product", "product_amount", "product_unit",
                     "lbs_ai_reported", "lbs_unit", "product_kind", "vegcon_reason", "efis_rep", "wo_treated_qty", "wo_treated_uom"])
        wr.writerows(side)
    with open(os.path.join(a.out, "caltrans-d12-operator.csv"), "w", encoding="utf-8", newline="") as f:
        wr = csv.writer(f, lineterminator="\n")
        wr.writerow(["operator_id", "name", "entity_type", "county", "agent"])
        wr.writerow([OWNER, "CALTRANS DISTRICT 12", "State agency", "", ""])
    json.dump(summary, open(os.path.join(a.out, "normalize_summary.json"), "w"), indent=1)
    print(json.dumps({k: summary[k] for k in ("work_orders", "product_quantity_rows", "placed_rows", "unplaced_rows",
                                              "placement_rate", "rows_with_amount", "lbs_ai_loaded_total", "parse_failure_count")}))


if __name__ == "__main__":
    main()
