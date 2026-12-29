#!/usr/bin/env python3
"""Normalize Shasta County PRA #26-2510 Ag Dept - DPW roadside spray log (2020-2026).

Reads the application-level spreadsheet ("Ag Dept - DPW spray record 2020 -2026.xlsx"),
joins each application to its Site ID lookup table at the bottom of Sheet1, converts
UTM 10T GPS coordinates to WGS84 lat/lon, and uses verified road-midpoint / PLSS
coordinates for non-UTM county road sites.

Privacy: strips all staff names/initials (Recorder and crew columns), free-text
Comments, and street numbers from site descriptions. Raw workbook stays off-repo.

Note on MSPUR files in #26-2510:
- Shasta County Dept Ag MSPUR 2020-2026 (288 rows): 2022-2025 (243 rows) duplicate
  existing unmapped DPR PUR rows (45224500001-45254500001); 2026 (45 rows) has no
  coordinates. Already committed as clean CSV in data/incoming/2026-12/shasta/.
- Redding Spray Service MSPUR 2020-2026 (56 rows): county-wide monthly summaries
  submitted to DPR with no coordinates. Committed as clean CSV; not double-loaded.

Usage:
    python3 data/incoming/2026-12/normalize_shasta_26_2510.py <path-to-dpw-xlsx>
"""
from __future__ import annotations

import csv
import datetime
import math
import re
import sys
from collections import Counter
from pathlib import Path

import openpyxl

OUT_CSV = Path(__file__).resolve().parent / "shasta" / "shasta-26-2510-dpw-applications.csv"

# Active ingredient lookup and lb AI per oz (fluid oz for liquids, dry oz for DF/DG)
# Pure adjuvants/surfactants (Inlet, Super Spreader MSO, Grounded, Hasten, Efficax, Crosshair)
# are excluded so application counts and pounds reflect pesticide active ingredients only.
HERBICIDES: dict[str, tuple[str, str, float]] = {
    "Transline":      ("TRANSLINE", "CLOPYRALID, MONOETHANOLAMINE SALT", 3.72 / 128.0),
    "Weedone LV4":    ("WEEDONE LV4", "2,4-D, 2-ETHYLHEXYL ESTER", 5.73 / 128.0),
    "Milestone":      ("MILESTONE", "AMINOPYRALID, TRIISOPROPANOLAMINE SALT", 3.84 / 128.0),
    "Garlon 4-Ultra": ("GARLON 4 ULTRA", "TRICLOPYR, BUTOXYETHYL ESTER", 5.56 / 128.0),
    "Telar":          ("TELAR XP", "CHLORSULFURON", 0.75 / 16.0),
    "Banvel":         ("BANVEL", "DICAMBA, DIMETHYLAMINE SALT", 4.82 / 128.0),
    "Method":         ("METHOD 240SL", "AMINOCYCLOPYRACHLOR, POTASSIUM SALT", 2.40 / 128.0),
    "Ranger Pro":     ("RANGER PRO", "GLYPHOSATE, ISOPROPYLAMINE SALT", 4.00 / 128.0),
    "Perspective":    ("PERSPECTIVE", "AMINOCYCLOPYRACHLOR; CHLORSULFURON", 0.553 / 16.0),
    "Weedar 64":      ("WEEDAR 64", "2,4-D, DIMETHYLAMINE SALT", 4.57 / 128.0),
    "Garlon 3A":      ("GARLON 3A", "TRICLOPYR, TRIETHYLAMINE SALT", 4.18 / 128.0),
    "Polaris":        ("POLARIS", "IMAZAPYR, ISOPROPYLAMINE SALT", 2.45 / 128.0),
    "Roundup Pro":    ("ROUNDUP PRO", "GLYPHOSATE, ISOPROPYLAMINE SALT", 4.00 / 128.0),
    "Esplanade":      ("ESPLANADE 200 SC", "INDAZIFLAM", 1.67 / 128.0),
}

ADJUVANTS = {"Inlet", "Super Spreader MSO", "Grounded", "Hasten", "Efficax", "Crosshair"}

# Verified WGS84 midpoints for non-UTM Shasta County road/TRS sites
ROAD_COORDS: dict[int, tuple[float, float]] = {
    1023: (40.999412, -121.433219),
    1096: (41.054541, -121.389104),
    1097: (41.00296, -121.438545),
    1136: (41.058393, -121.389051),
    1150: (41.065943, -121.344654),
    1152: (40.925997, -121.460857),
    1155: (41.050142, -121.341041),
    1164: (41.040215, -121.388548),
    1192: (41.003555, -121.439959),
    1219: (41.003555, -121.439959),
    1223: (41.046397, -121.331396),
    1425: (40.95878, -121.44116),
    1452: (41.017361, -121.434972),
    2127: (40.883068, -121.647761),
    3173: (40.806573, -121.513592),
    3265: (40.925997, -121.460857),
    4061: (40.998996, -121.931343),
    4229: (40.865573, -121.849391),
    6126: (40.970013, -122.436676),
    6210: (41.210843, -122.14932),
    6469: (41.019889, -122.401125),
    7009: (40.405144, -122.354525),
    7046: (40.6244, -122.418075),
    7074: (40.680896, -122.403385),
    7090: (40.504742, -122.414733),
    7180: (40.561082, -122.300548),
    7215: (40.434837, -122.278442),
    7239: (40.57402, -122.480599),
    7467: (40.479589, -122.293203),
    7474: (40.477772, -122.45447),
    7490: (40.434424, -122.28312),
    7491: (40.434424, -122.28312),
    7492: (40.639954, -122.36698),
    7510: (40.443031, -122.368701),
    7524: (40.571046, -122.317236),
    7536: (40.615797, -122.234327),
    7542: (40.494841, -122.38646),
    7543: (40.45683, -122.300981),
    7549: (40.483997, -122.35232),
    7552: (40.48135, -122.346058),
    7557: (40.437482, -122.287361),
    7560: (40.48135, -122.346058),
    7564: (40.446254, -121.867245),
    7566: (40.560368, -122.452808),
    7569: (40.570986, -122.426386),
    7581: (40.635714, -122.392301),
    7583: (40.560572, -122.386181),
}

TRS_SITES = {1425, 2127, 4229, 6126, 7074}

UTM_RE = re.compile(r"10T\s+(\d{6})\s+(\d{7})")
ADDR_RE = re.compile(r"\b\d{3,6}\s+[A-Za-z0-9.\s]+?(?:Rd\.?|Road|St\.?|Street|Ave\.?|Blvd\.?|Dr\.?|Ln\.?|Ct\.?)\b", re.I)


def utm10n_to_latlon(easting: float, northing: float) -> tuple[float, float]:
    a = 6378137.0
    e = 0.0818191908426215
    e1sq = 0.00673949674227643
    k0 = 0.9996
    x = easting - 500000.0
    y = northing
    M = y / k0
    mu = M / (a * (1 - e**2 / 4 - 3 * e**4 / 64 - 5 * e**6 / 256))
    e1 = (1 - math.sqrt(1 - e**2)) / (1 + math.sqrt(1 - e**2))
    J1 = 3 * e1 / 2 - 27 * e1**3 / 32
    J2 = 21 * e1**2 / 16 - 55 * e1**4 / 32
    J3 = 151 * e1**3 / 96
    J4 = 1097 * e1**4 / 512
    fp = mu + J1 * math.sin(2 * mu) + J2 * math.sin(4 * mu) + J3 * math.sin(6 * mu) + J4 * math.sin(8 * mu)
    C1 = e1sq * math.cos(fp) ** 2
    T1 = math.tan(fp) ** 2
    R1 = a * (1 - e**2) / (1 - e**2 * math.sin(fp) ** 2) ** 1.5
    N1 = a / math.sqrt(1 - e**2 * math.sin(fp) ** 2)
    D = x / (N1 * k0)
    Q1 = N1 * math.tan(fp) / R1
    Q2 = D**2 / 2
    Q3 = (5 + 3 * T1 + 10 * C1 - 4 * C1**2 - 9 * e1sq) * D**4 / 24
    Q4 = (61 + 90 * T1 + 298 * C1 + 45 * T1**2 - 3 * C1**2 - 252 * e1sq) * D**6 / 720
    lat = math.degrees(fp - Q1 * (Q2 - Q3 + Q4))
    Q5 = D
    Q6 = (1 + 2 * T1 + C1) * D**3 / 6
    Q7 = (5 - 2 * C1 + 28 * T1 - 3 * C1**2 + 8 * e1sq + 24 * T1**2) * D**5 / 120
    lon = -123.0 + math.degrees((Q5 - Q6 + Q7) / math.cos(fp))
    return round(lat, 6), round(lon, 6)


def clean_site_label(sid: int, desc: str) -> str:
    # Strip street numbers and verbose GPS notes, keep only general road/area label
    s = desc.split(";")[0].strip() if ";" in desc else desc.strip()
    s = ADDR_RE.sub("", s).strip(" ,;-")
    s = re.sub(r"\s+", " ", s)
    if len(s) > 60:
        s = s[:60].rsplit(" ", 1)[0]
    return f"Site {sid}: {s}" if s else f"Site {sid}"


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: normalize_shasta_26_2510.py <path-to-xlsx>", file=sys.stderr)
        sys.exit(2)

    wb = openpyxl.load_workbook(sys.argv[1], read_only=True, data_only=True)
    rows = list(wb["Sheet1"].iter_rows(values_only=True))
    wb.close()

    hdr_idx = next(i for i, r in enumerate(rows) if r and r[0] == "Site ID")
    app_rows = [r for r in rows[1:hdr_idx] if r and any(r)]
    site_rows = [r for r in rows[hdr_idx + 1 :] if r and any(r)]

    sites: dict[int, dict] = {}
    for r in site_rows:
        sid = int(r[0])
        species = str(r[1] or "").strip()
        acres = float(r[2]) if isinstance(r[2], (int, float)) else None
        ltype_raw = str(r[3] or "").strip().lower()
        land_type = "rangeland" if ltype_raw == "rangeland" else "roadside"
        desc = str(r[4] or "")
        utms = UTM_RE.findall(desc)
        if utms:
            pts = [utm10n_to_latlon(int(e), int(n)) for e, n in utms]
            lat = round(sum(p[0] for p in pts) / len(pts), 6)
            lon = round(sum(p[1] for p in pts) / len(pts), 6)
            lq = "gps-utm" if len(pts) == 1 else "low-multi-patch-utm"
        elif sid in ROAD_COORDS:
            lat, lon = ROAD_COORDS[sid]
            lq = "approx-plss-section" if sid in TRS_SITES else "low-road-midpoint"
        else:
            lat, lon, lq = None, None, "unmapped"
        sites[sid] = {
            "species": species,
            "acres": acres,
            "land_type": land_type,
            "lat": lat,
            "lon": lon,
            "loc_quality": lq,
            "label": clean_site_label(sid, desc),
        }

    out_rows = []
    skipped_manual = 0
    skipped_adj = 0
    skipped_unknown = Counter()
    lq_counts = Counter()

    for row_num, r in enumerate(app_rows, 1):
        sid = int(r[0]) if r[0] is not None else None
        dt = r[1]
        if isinstance(dt, datetime.datetime):
            date_s = dt.strftime("%Y-%m-%d")
            year = dt.year
        else:
            date_s = str(dt or "")[:10]
            year = int(date_s[:4]) if date_s[:4].isdigit() else None
        if not year or year < 2020 or year > 2026:
            continue

        gal = float(r[20]) if len(r) > 20 and isinstance(r[20], (int, float)) else 0.0
        pct = float(r[4]) if len(r) > 4 and isinstance(r[4], (int, float)) else None
        sinfo = sites.get(sid) if sid is not None else None
        lat = sinfo["lat"] if sinfo else None
        lon = sinfo["lon"] if sinfo else None
        lq = sinfo["loc_quality"] if sinfo else "unmapped"
        land_type = sinfo["land_type"] if sinfo else "roadside"
        project = sinfo["label"] if sinfo else (f"Site {sid}" if sid is not None else "Shasta DPW Roadside")
        acres = None
        if sinfo and sinfo["acres"] and pct:
            acres = round(sinfo["acres"] * (pct / 100.0), 3)

        row_herbs = 0
        for slot, (ci, ri) in enumerate(((8, 9), (10, 11), (12, 13), (14, 15), (16, 17), (18, 19)), 1):
            ch = str(r[ci]).strip() if ci < len(r) and r[ci] is not None else ""
            if not ch:
                continue
            if ch in ADJUVANTS:
                skipped_adj += 1
                continue
            if ch not in HERBICIDES:
                skipped_unknown[ch] += 1
                continue
            prod, ai, lbs_per_oz = HERBICIDES[ch]
            rate = float(r[ri]) if ri < len(r) and isinstance(r[ri], (int, float)) else 0.0
            lbs_ai = round(rate * (gal / 100.0) * lbs_per_oz, 4) if gal > 0 and rate > 0 else None
            row_herbs += 1
            lq_counts[lq] += 1
            out_rows.append({
                "app_id": f"cpra:shasta-ag-dpw:{year}:{row_num:04d}:{slot}",
                "source": "cpra-shasta-ag-dpw",
                "region": "shasta-cascade",
                "date": date_s,
                "year": year,
                "lat": lat if lat is not None else "",
                "lon": lon if lon is not None else "",
                "county": "Shasta",
                "land_type": land_type,
                "owner": "SHASTA COUNTY DEPT OF AG (DPW ROADSIDE)",
                "product": prod,
                "active_ingredient": ai,
                "amount": lbs_ai if lbs_ai is not None else "",
                "unit": "lbs" if lbs_ai is not None else "",
                "method": "ground",
                "activity": sinfo["species"] if sinfo and sinfo["species"] else "roadside weed control",
                "project": project,
                "status": "completed",
                "acres": acres if acres is not None else "",
                "loc_quality": lq,
            })
        if row_herbs == 0:
            skipped_manual += 1

    OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    fields = [
        "app_id", "source", "region", "date", "year", "lat", "lon", "county",
        "land_type", "owner", "product", "active_ingredient", "amount", "unit",
        "method", "activity", "project", "status", "acres", "loc_quality",
    ]
    with OUT_CSV.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(out_rows)

    tot_lbs = sum(float(r["amount"]) for r in out_rows if r["amount"] != "")
    mapped = sum(1 for r in out_rows if r["lat"] != "")
    dates = [r["date"] for r in out_rows if r["date"]]
    print(f"Shasta DPW: raw_app_rows={len(app_rows)}, normalized_herbicide_rows={len(out_rows)}, mapped={mapped}, unmapped={len(out_rows)-mapped}")
    print(f"  skipped_manual_or_adjuvant_only_rows={skipped_manual}, skipped_adjuvant_entries={skipped_adj}, unknown_chems={dict(skipped_unknown)}")
    print(f"  total_lbs_ai={tot_lbs:.2f}, date_range={min(dates)}..{max(dates)}")
    print(f"  loc_quality={dict(lq_counts)}")


if __name__ == "__main__":
    main()
