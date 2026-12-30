#!/usr/bin/env python3
"""Build shareable per-chemical herbicide maps and pages.

USGS county kilograms come from data/usgs_county_8_herbicides_2013_2019.csv.gz.
California uses CDPR Pesticide Use Report county chemical subtotals (public
archive text files). Does not query Supabase.

Usage:
  python3 build/gen_chemical_maps.py
"""
from __future__ import annotations

import csv
import gzip
import io
import json
import math
import os
import re
import ssl
import urllib.request
import zipfile
from collections import defaultdict
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
import shapefile

ROOT = Path(__file__).resolve().parents[1]
CACHE = Path(os.environ.get("CHEMMAP_CACHE", str(ROOT / ".chemmap-cache")))
KG_TO_LB = 2.20462262
MIN_HIGH_LB = 1000  # skip empty or negligible state-chemical combinations
SITE = "https://www.spraymapca.org"

CHEMS = [
    ("atrazine", "Atrazine", "ATRAZINE"),
    ("glyphosate", "Glyphosate", "GLYPHOSATE"),
    ("2-4-d", "2,4-D", "2,4-D"),
    ("paraquat", "Paraquat", "PARAQUAT"),
    ("dicamba", "Dicamba", "DICAMBA"),
    ("glufosinate", "Glufosinate", "GLUFOSINATE"),
    ("triclopyr", "Triclopyr", "TRICLOPYR"),
    ("simazine", "Simazine", "SIMAZINE"),
]
CHEM_BY_SLUG = {s: (s, name, key) for s, name, key in CHEMS}
USGS_KEY = {key: slug for slug, name, key in CHEMS}

FIPS_TO_ABBR = dict(zip(
    "01 04 05 06 08 09 10 12 13 16 17 18 19 20 21 22 23 24 25 26 27 28 29 30 31 32 33 34 35 36 37 38 39 40 41 42 44 45 46 47 48 49 50 51 53 54 55 56".split(),
    "AL AZ AR CA CO CT DE FL GA ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY".split(),
))
ABBR_TO_FIPS = {v: k for k, v in FIPS_TO_ABBR.items()}
STATE_NAMES = {
    "AL": "Alabama", "AZ": "Arizona", "AR": "Arkansas", "CA": "California", "CO": "Colorado",
    "CT": "Connecticut", "DE": "Delaware", "FL": "Florida", "GA": "Georgia", "ID": "Idaho",
    "IL": "Illinois", "IN": "Indiana", "IA": "Iowa", "KS": "Kansas", "KY": "Kentucky",
    "LA": "Louisiana", "ME": "Maine", "MD": "Maryland", "MA": "Massachusetts", "MI": "Michigan",
    "MN": "Minnesota", "MS": "Mississippi", "MO": "Missouri", "MT": "Montana", "NE": "Nebraska",
    "NV": "Nevada", "NH": "New Hampshire", "NJ": "New Jersey", "NM": "New Mexico", "NY": "New York",
    "NC": "North Carolina", "ND": "North Dakota", "OH": "Ohio", "OK": "Oklahoma", "OR": "Oregon",
    "PA": "Pennsylvania", "RI": "Rhode Island", "SC": "South Carolina", "SD": "South Dakota",
    "TN": "Tennessee", "TX": "Texas", "UT": "Utah", "VT": "Vermont", "VA": "Virginia",
    "WA": "Washington", "WV": "West Virginia", "WI": "Wisconsin", "WY": "Wyoming",
    "AK": "Alaska", "HI": "Hawaii",
}
STATE_SLUGS = {abbr: name.lower().replace(" ", "-") for abbr, name in STATE_NAMES.items()}

CDPR_FILES = {
    2020: "https://files.cdpr.ca.gov/pub/outgoing/pur/data/2020_PUR_report_textfiles/County_totals/2020_chemical_subtotals_by_county_pounds_applied_ag_apps_acres_treated.txt",
    2021: "https://files.cdpr.ca.gov/pub/outgoing/pur/data/2021_PUR_report_textfiles/County_totals/2021_chemical_subtotals_by_county_pounds_applied_ag_apps_acres_treated.txt",
    2022: "https://files.cdpr.ca.gov/pub/outgoing/pur/data/2022_PUR_report_textfiles/County_totals/2022_chemical_subtotals_by_county_pounds_applied_ag_apps_acres_treated.txt",
    2023: "https://files.cdpr.ca.gov/pub/outgoing/pur/data/2023_pur_report_textfiles/County_totals/2023_chemical_subtotals_by_county_pounds_apps_acres.txt",
}
CDPR_2024_ZIP = "https://files.cdpr.ca.gov/pub/outgoing/pur/data/2024_pur_report_textfiles.zip"
# 2021 boundaries still use Connecticut counties. Later cartographic files use planning regions, which do not match USGS county FIPS.
CENSUS_SHP = "https://www2.census.gov/geo/tiger/GENZ2021/shp/cb_2021_us_county_20m.zip"
CENSUS_NAMES = "https://www2.census.gov/geo/docs/reference/codes2020/national_county2020.txt"

FONT_REG = "/usr/share/fonts/truetype/macos/Inter-Regular.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/macos/Inter-Bold.ttf"
if not os.path.exists(FONT_REG):
    FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

COLORS = ["#1a2f4c", "#2d4a6e", "#6d4c2a", "#b45a1e", "#df571e", "#e6432e"]
MISSING = "#243044"
BG = "#0b1220"


def fetch(url, dest: Path):
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 0:
        return dest
    print("download", url)
    ctx = ssl.create_default_context()
    with urllib.request.urlopen(url, context=ctx, timeout=120) as r, open(dest, "wb") as f:
        f.write(r.read())
    return dest


def font(size, bold=False):
    return ImageFont.truetype(FONT_BOLD if bold else FONT_REG, size)


def fmt_lb(n):
    if n is None:
        return "missing"
    n = float(n)
    sign = "-" if n < 0 else ""
    n = abs(n)
    if n >= 1_000_000:
        return f"{sign}{n/1_000_000:.2f}M lb"
    if n >= 10_000:
        return f"{sign}{n/1_000:.1f}K lb"
    return f"{sign}{n:,.0f} lb"


def fmt_int(n):
    return f"{int(round(n)):,}"


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def lerp_color(t):
    t = max(0.0, min(1.0, t))
    stops = [hex_rgb(c) for c in COLORS]
    x = t * (len(stops) - 1)
    i = min(int(x), len(stops) - 2)
    f = x - i
    a, b = stops[i], stops[i + 1]
    return tuple(int(a[k] + (b[k] - a[k]) * f) for k in range(3))


def load_county_names():
    path = fetch(CENSUS_NAMES, CACHE / "geo" / "national_county2020.txt")
    names = {}
    with open(path, encoding="latin-1") as f:
        next(f)
        for line in f:
            parts = line.rstrip("\n").split("|")
            if len(parts) < 5:
                continue
            st, cnty, name = parts[1], parts[2], parts[4]
            names[st + cnty] = name
    return names


def load_shapes():
    zpath = fetch(CENSUS_SHP, CACHE / "geo" / "cb_2021_us_county_20m.zip")
    shpdir = CACHE / "geo" / "shp2021"
    if not (shpdir / "cb_2021_us_county_20m.shp").exists():
        shpdir.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(zpath) as z:
            z.extractall(shpdir)
    reader = shapefile.Reader(str(shpdir / "cb_2021_us_county_20m"))
    fields = [f[0] for f in reader.fields[1:]]
    out = []
    for sr in reader.iterShapeRecords():
        rec = dict(zip(fields, sr.record))
        geoid = rec["STATEFP"] + rec["COUNTYFP"]
        rings = []
        pts = sr.shape.points
        parts = list(sr.shape.parts) + [len(pts)]
        for i in range(len(parts) - 1):
            ring = pts[parts[i]:parts[i + 1]]
            if len(ring) >= 3:
                rings.append(ring)
        out.append((geoid, rec["STATEFP"], rings))
    return out


def project_rings(rings, lon0):
    cos_lat = math.cos(math.radians(lon0))
    return [[(x * cos_lat, y) for x, y in ring] for ring in rings]


def bounds(projected):
    xs, ys = [], []
    for rings in projected:
        for ring in rings:
            for x, y in ring:
                xs.append(x)
                ys.append(y)
    return min(xs), min(ys), max(xs), max(ys)


def fit_transform(b, box):
    minx, miny, maxx, maxy = b
    x0, y0, x1, y1 = box
    bw, bh = max(maxx - minx, 1e-6), max(maxy - miny, 1e-6)
    pad = 0.04
    sx = (x1 - x0) * (1 - 2 * pad) / bw
    sy = (y1 - y0) * (1 - 2 * pad) / bh
    s = min(sx, sy)
    cx = (minx + maxx) / 2
    cy = (miny + maxy) / 2
    mx = (x0 + x1) / 2
    my = (y0 + y1) / 2

    def tf(x, y):
        return mx + (x - cx) * s, my - (y - cy) * s

    return tf


def load_usgs():
    path = ROOT / "data" / "usgs_county_8_herbicides_2013_2019.csv.gz"
    rows = []
    with gzip.open(path, "rt") as f:
        for row in csv.DictReader(f):
            rows.append(row)
    return rows


def aggregate_usgs(rows):
    county = {}  # (geoid, chem) -> dict
    state_year = defaultdict(lambda: {"low": 0.0, "high": 0.0, "missing_low": 0, "n": 0})
    for row in rows:
        st, cnty = row["state_fips"], row["county_fips"]
        geoid = st + cnty
        chem = USGS_KEY[row["compound"]]
        year = int(row["year"])
        high = float(row["epest_high_kg"]) * KG_TO_LB
        low_raw = row["epest_low_kg"]
        low = None if low_raw == "" else float(low_raw) * KG_TO_LB
        rec = county.setdefault((geoid, chem), {
            "years": {}, "low": 0.0, "high": 0.0, "missing_low_years": 0, "years_with_high": 0
        })
        rec["years"][year] = {"low": low, "high": high, "status": row["status"]}
        rec["high"] += high
        rec["years_with_high"] += 1
        if low is None:
            rec["missing_low_years"] += 1
        else:
            rec["low"] += low
        sy = state_year[(st, chem, year)]
        sy["high"] += high
        sy["n"] += 1
        if low is None:
            sy["missing_low"] += 1
        else:
            sy["low"] += low
    return county, state_year


def reconcile(state_year):
    farm = json.loads((ROOT / "data" / "farm_use_estimates.json").read_text())
    name_map = {"atrazine": "atrazine", "paraquat": "paraquat", "dicamba": "dicamba", "2-4-d": "2,4-D"}
    mismatches = []
    compared = 0
    for abbr, chems in farm["states"].items():
        st = ABBR_TO_FIPS[abbr]
        for farm_name, years in chems.items():
            slug = {"atrazine": "atrazine", "paraquat": "paraquat", "dicamba": "dicamba", "2,4-D": "2-4-d"}[farm_name]
            for year, pair in years.items():
                compared += 1
                sy = state_year.get((st, slug, int(year)))
                if not sy:
                    mismatches.append((abbr, farm_name, year, "missing county rows", pair, None))
                    continue
                got = [round(sy["low"]), round(sy["high"])]
                if got != pair:
                    mismatches.append((abbr, farm_name, year, pair, got, sy["missing_low"]))
    return {"compared": compared, "mismatches": mismatches}


def ca_ai(name: str):
    n = name.upper().strip()
    if n == "ATRAZINE" or n.startswith("ATRAZINE,"):
        return "atrazine"
    if n == "GLYPHOSATE" or n.startswith("GLYPHOSATE,") or n.startswith("GLYPHOSATE-"):
        return "glyphosate"
    if n.startswith("2,4-DB") or n.startswith("2,4-DP") or n.startswith("2-(2,4-D"):
        return None
    if n == "2,4-D" or n.startswith("2,4-D,") or n.startswith("2,4-DICHLOROPHENOXYACETIC ACID"):
        return "2-4-d"
    if n == "PARAQUAT" or n.startswith("PARAQUAT ") or n.startswith("PARAQUAT,"):
        return "paraquat"
    # Dicamba is 3,6-dichloro-o-anisic acid / 3,6-dichloro-2-methoxybenzoic acid.
    # CDPR's main California form is named as the diglycolamine salt of that acid.
    if (
        n == "DICAMBA"
        or n.startswith("DICAMBA,")
        or n.startswith("DICAMBA ")
        or "3,6-DICHLORO-O-ANISIC ACID" in n
        or "3,6-DICHLORO-2-METHOXYBENZOIC" in n
        or "DICHLORO-O-ANISIC ACID" in n
    ):
        return "dicamba"
    if n.startswith("GLUFOSINATE"):
        return "glufosinate"
    if n == "TRICLOPYR" or n.startswith("TRICLOPYR ") or n.startswith("TRICLOPYR,"):
        return "triclopyr"
    if n.startswith("SIMAZINE"):
        return "simazine"
    return None


def parse_pounds(v):
    v = (v or "").strip()
    if not v or v.startswith("<"):
        return 0.0
    return float(v)


def load_ca_pur():
    totals = defaultdict(lambda: defaultdict(lambda: defaultdict(float)))  # chem -> county -> year -> lb
    salts = defaultdict(set)
    for year, url in CDPR_FILES.items():
        path = fetch(url, CACHE / "cdpr" / f"{year}.txt")
        with open(path, encoding="latin-1") as f:
            reader = csv.DictReader(f, delimiter="\t")
            for row in reader:
                chem = ca_ai(row["Chemical"])
                if not chem:
                    continue
                county = row["County"].strip().title().replace("Of", "of")
                if county == "Los Angeles":
                    county = "Los Angeles"
                totals[chem][county][year] += parse_pounds(row["Pounds_Applied"])
                salts[chem].add(row["Chemical"])
    zpath = fetch(CDPR_2024_ZIP, CACHE / "cdpr" / "2024.zip")
    with zipfile.ZipFile(zpath) as z:
        raw = z.read("2024_pur_report_textfiles/County_totals/2024_chemical_subtotals_by_county_pounds_apps_acres.txt")
    text = raw.decode("latin-1")
    reader = csv.DictReader(io.StringIO(text), delimiter="\t")
    for row in reader:
        chem = ca_ai(row["Chemical"])
        if not chem:
            continue
        county = row["County"].strip().title()
        totals[chem][county][2024] += parse_pounds(row["Pounds_Applied"])
        salts[chem].add(row["Chemical"])
    path_2025 = ROOT / "data" / "cdpr_pur_2025_county_chemical.csv"
    with open(path_2025, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            chem = ca_ai(row["Chemical"])
            if not chem:
                continue
            county = row["County"].strip().title()
            totals[chem][county][2025] += parse_pounds(row["Pounds_Applied"])
            salts[chem].add(row["Chemical"])
    return totals, salts


def ca_county_fips(names):
    out = {}
    for geoid, name in names.items():
        if geoid.startswith("06"):
            out[name.replace(" County", "")] = geoid
            out[name] = geoid
    return out


def fmt_break(n):
    n = float(n)
    if n >= 1_000_000:
        return f"{n/1_000_000:.1f}M"
    if n >= 10_000:
        return f"{n/1000:.0f}K"
    if n >= 1000:
        return f"{n/1000:.1f}K"
    return f"{n:.0f}"


def quantile_breaks(values, n_classes=6):
    present = sorted(v for v in values.values() if v is not None and v > 0)
    if not present:
        return []
    raw = []
    for i in range(1, n_classes):
        idx = min(len(present) - 1, max(0, int(round(i * len(present) / n_classes)) - 1))
        raw.append(present[idx])
    breaks = []
    for b in raw:
        if not breaks or b > breaks[-1]:
            breaks.append(b)
    return breaks


def class_index(value, breaks):
    if value is None:
        return None
    if value <= 0 or not breaks:
        return 0
    for i, edge in enumerate(breaks):
        if value <= edge:
            return i
    return min(len(breaks), len(COLORS) - 1)


def color_for(value, breaks):
    idx = class_index(value, breaks)
    if idx is None:
        return hex_rgb(MISSING)
    return hex_rgb(COLORS[min(idx, len(COLORS) - 1)])


def legend_labels(breaks):
    if not breaks:
        return ["0"]
    labels = [f"≤ {fmt_break(breaks[0])} lb"]
    for i in range(1, len(breaks)):
        labels.append(f"{fmt_break(breaks[i-1])}–{fmt_break(breaks[i])} lb")
    labels.append(f"> {fmt_break(breaks[-1])} lb")
    return labels


def legend_html(breaks, missing_label="No estimate"):
    labels = legend_labels(breaks)
    swatches = []
    for i, label in enumerate(labels):
        color = COLORS[min(i, len(COLORS) - 1)]
        swatches.append(f'<span class="swatch"><i style="background:{color}"></i>{html_escape(label)}</span>')
    swatches.append(f'<span class="swatch"><i class="na"></i>{html_escape(missing_label)}</span>')
    return '<div class="legend">' + "".join(swatches) + "</div>"


def years_with_prelim(years):
    span = f"{years[0]}–{years[-1]}" if years[0] != years[-1] else str(years[0])
    if years[-1] >= 2019:
        return f"{span} (2018–19 preliminary)"
    if years[-1] == 2018:
        return f"{span} (2018 preliminary)"
    return span


def draw_preview(path, title, place, years, source, total_line, latest_line, shapes, values, lat0, highlight=None):
    W, H = 1540, 946
    img = Image.new("RGB", (W, H), hex_rgb(BG))
    draw = ImageDraw.Draw(img)
    map_box = (20, 24, 990, 850)
    projected = []
    geoids = []
    for geoid, rings in shapes:
        projected.append(project_rings(rings, lat0))
        geoids.append(geoid)
    tf = fit_transform(bounds(projected), map_box)
    breaks = quantile_breaks(values)
    for geoid, rings in zip(geoids, projected):
        fill = color_for(values.get(geoid), breaks)
        outline = (255, 255, 255) if highlight and geoid == highlight else hex_rgb(BG)
        width = 3 if highlight and geoid == highlight else 1
        for ring in rings:
            pts = [tf(x, y) for x, y in ring]
            draw.polygon(pts, fill=fill, outline=outline)
            if width > 1:
                draw.line(pts + [pts[0]], fill=outline, width=width)
    labels = legend_labels(breaks)
    x0 = 36
    y0 = 868
    for i, label in enumerate(labels):
        color = hex_rgb(COLORS[min(i, len(COLORS) - 1)])
        draw.rectangle((x0, y0, x0 + 22, y0 + 18), fill=color, outline=(48, 54, 61))
        draw.text((x0 + 28, y0 - 1), label, font=font(15), fill=(201, 209, 217))
        x0 += 28 + max(78, 8 * len(label))
    draw.rectangle((x0, y0, x0 + 22, y0 + 18), fill=hex_rgb(MISSING), outline=(48, 54, 61))
    draw.text((x0 + 28, y0 - 1), "No estimate", font=font(15), fill=(201, 209, 217))

    # right panel
    x = 1010
    draw.text((x, 48), "SPRAYMAP", font=font(22, True), fill=(63, 185, 80))
    draw.text((x, 110), title.upper(), font=font(64, True), fill=(255, 255, 255))
    draw.text((x, 190), place, font=font(36, True), fill=(227, 179, 65))
    draw.text((x, 250), years, font=font(26, True), fill=(230, 237, 243))
    draw.text((x, 320), total_line, font=font(28, True), fill=(230, 237, 243))
    # wrap latest/source
    y = 380
    for line in latest_line:
        draw.text((x, y), line, font=font(22), fill=(201, 209, 217))
        y += 32
    y += 18
    for line in source:
        draw.text((x, y), line, font=font(20), fill=(157, 167, 179))
        y += 30
    draw.text((x, 860), "spraymapca.org", font=font(24, True), fill=(88, 166, 255))
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path, "PNG", optimize=True, compress_level=9)
    return breaks


def svg_map(shapes, values, lat0, width=980, height=820, min_step=1.2):
    projected = []
    geoids = []
    for geoid, rings in shapes:
        projected.append(project_rings(rings, lat0))
        geoids.append(geoid)
    tf = fit_transform(bounds(projected), (8, 8, width - 8, height - 8))
    breaks = quantile_breaks(values)
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img">']
    for geoid, rings in zip(geoids, projected):
        fill = "#{:02x}{:02x}{:02x}".format(*color_for(values.get(geoid), breaks))
        d = []
        for ring in rings:
            pts = [tf(x, y) for x, y in ring]
            kept = [pts[0]]
            for pt in pts[1:]:
                if abs(pt[0] - kept[-1][0]) + abs(pt[1] - kept[-1][1]) >= min_step:
                    kept.append(pt)
            if len(kept) < 3:
                kept = pts[:3] if len(pts) >= 3 else pts
            cmds = []
            for i, (px, py) in enumerate(kept):
                cmds.append(("M" if i == 0 else "L") + f"{px:.1f},{py:.1f}")
            cmds.append("Z")
            d.append("".join(cmds))
        parts.append(f'<path data-fips="{geoid}" fill="{fill}" d="{"".join(d)}"><title>{geoid}</title></path>')
    parts.append("</svg>")
    return "".join(parts)


def html_escape(s):
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;"))


def chem_switch_html(scope, current, available, state_slug=None):
    items = []
    for slug, name, _ in CHEMS:
        if slug not in available:
            continue
        if scope == "national":
            href = f"/chemicals/{slug}/"
        elif scope == "california":
            href = f"/chemicals/{slug}/california/"
        else:
            href = f"/states/{state_slug}/chemicals/{slug}/"
        if slug == current:
            items.append(f'<li><span class="here">{html_escape(name)}</span></li>')
        else:
            items.append(f'<li><a href="{href}">{html_escape(name)}</a></li>')
    return '<div class="chem-switch"><h2>Switch chemical</h2><ul>' + "".join(items) + "</ul></div>"


USGS_NOTE = (
    '<p class="newer" id="newer-records">These are the newest county-level estimates published. '
    'USGS says final 2018–2022 estimates are due in March 2027 '
    '(<a href="https://water.usgs.gov/nawqa/pnsp/usage/maps/county-level/">USGS county-level maps</a>). '
    '<span data-newer-records>No newer county-level figures are published.</span></p>'
)

STATE_FIGURES_SECTION = (
    '<section class="state-figures" id="state-figures">'
    "<h2>Newer figures published by the state</h2>"
    '<p class="lead-note">These figures are published by the state as sales, reported use, or surveys. '
    "They measure different things from the USGS farm-use estimates on the map. "
    "They are not added to those estimates or to any spray totals.</p>"
    '<div id="state-figures-body"><p class="note">Loading the state figures.</p></div>'
    "</section>"
)

FIGURES_ONLY_SECTION = (
    '<section class="state-figures" id="state-figures">'
    "<h2>Figures published by the state</h2>"
    '<p class="lead-note">These figures are published by the state as sales, reported use, or surveys. '
    "They are not spray totals.</p>"
    '<div id="state-figures-body"><p class="note">Loading the state figures.</p></div>'
    "</section>"
)


def state_figures_relpath(slug, state_slug):
    path = ROOT / "data" / "state_figures" / slug / f"{state_slug}.json"
    if path.is_file():
        return f"/data/state_figures/{slug}/{state_slug}.json"
    return ""


def figures_only_pages():
    index_path = ROOT / "data" / "state_figures" / "index.json"
    if not index_path.is_file():
        return []
    payload = json.loads(index_path.read_text())
    out = []
    for item in payload.get("files", []):
        page = ROOT / "states" / item["state"] / "chemicals" / item["chemical"] / "index.html"
        if not page.is_file():
            out.append(item)
            continue
        text = page.read_text(encoding="utf-8")
        if 'data-source="state-figures"' in text:
            out.append(item)
    return out


def figures_only_html(item):
    slug = item["chemical"]
    state_slug = item["state"]
    chem_name = CHEM_BY_SLUG[slug][1]
    state_name = STATE_NAMES[item["state_abbr"]]
    figures_path = "/" + item["path"]
    data = json.loads((ROOT / item["path"]).read_text())
    years = []
    county_names = set()
    for kind in data.get("kinds", {}).values():
        for entry in kind.get("statewide") or []:
            years.append(int(entry["year"]))
        county_names.update((kind.get("counties") or {}).keys())
    year_label = f"{min(years)}–{max(years)}" if years and min(years) != max(years) else (str(years[0]) if years else "")
    switch = []
    for other, name, _ in CHEMS:
        other_page = ROOT / "states" / state_slug / "chemicals" / other / "index.html"
        other_figures = ROOT / "data" / "state_figures" / other / f"{state_slug}.json"
        if other != slug and not other_page.is_file() and not other_figures.is_file():
            continue
        if other == slug:
            switch.append(f'<li><span class="here">{html_escape(name)}</span></li>')
        elif other_page.is_file() or other_figures.is_file():
            switch.append(f'<li><a href="/states/{state_slug}/chemicals/{other}/">{html_escape(name)}</a></li>')
    lookup = lookup_block() if county_names else ""
    desc = (
        f"{chem_name} figures for {state_name} published by the state"
        + (f", {year_label}" if year_label else "")
        + ". These are sales, reported use, or survey figures. They are not spray totals."
    )
    image = f"/states/maps/{item['state_abbr'].lower()}.png"
    return page_html(
        title=f"{chem_name} figures, {state_name} | SprayMap",
        description=desc,
        canonical=f"/states/{state_slug}/chemicals/{slug}/",
        image=image,
        image_alt=f"{state_name} public herbicide and pesticide map by SprayMap",
        h1=f"{chem_name} in {state_name}",
        sub="Figures published by the state. These are sales, reported use, or survey figures. They are not spray totals.",
        svg="",
        panel=(
            f'<div class="chem-switch"><h2>Switch chemical</h2><ul>{"".join(switch)}</ul></div>'
            + lookup
            + f'<div class="actions"><a class="btn primary" href="/states/{state_slug}/">{html_escape(state_name)} state map</a>'
            + f'<a class="btn secondary" href="/chemicals/{slug}/">National {html_escape(chem_name)} map</a></div>'
            + '<p class="note">These figures come from state records. They are not spray totals.</p>'
        ),
        legend="",
        source_note="Sources are linked beside each figure.",
        extra_head=(
            f'<div id="chem-page" data-chem="{slug}" data-scope="state" data-state="{item["state_abbr"]}" '
            f'data-source="state-figures" data-state-figures="{figures_path}" hidden></div>'
        ),
        after_layout=FIGURES_ONLY_SECTION,
        show_map=False,
    )


def write_figures_only_pages():
    written = []
    for item in figures_only_pages():
        path = ROOT / "states" / item["state"] / "chemicals" / item["chemical"] / "index.html"
        write_html(path, figures_only_html(item))
        written.append(item)
    return written


def usgs_note_with_state_figures(latest_year):
    return (
        f'<p class="newer" id="newer-records">The USGS county estimates on this map end in {latest_year}. '
        "USGS says final 2018–2022 estimates are due in March 2027 "
        '(<a href="https://water.usgs.gov/nawqa/pnsp/usage/maps/county-level/">USGS county-level maps</a>). '
        "Newer figures published by the state are in the separate section below. "
        "Those figures are sales, reported use, or surveys, and they measure different things from the USGS estimates. "
        "<span data-newer-records></span></p>"
    )


def page_html(*, title, description, canonical, image, image_alt, h1, sub, svg, panel, source_note, extra_head="", legend="", usgs_note="", after_layout="", show_map=True):
    img_url = SITE + image
    can_url = SITE + canonical
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>{html_escape(title)}</title>
<meta name="description" content="{html_escape(description)}">
<link rel="canonical" href="{can_url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="SprayMap">
<meta property="og:url" content="{can_url}">
<meta property="og:title" content="{html_escape(title)}">
<meta property="og:description" content="{html_escape(description)}">
<meta property="og:image" content="{img_url}">
<meta property="og:image:width" content="1540">
<meta property="og:image:height" content="946">
<meta property="og:image:alt" content="{html_escape(image_alt)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:site" content="@SprayMap">
<meta name="twitter:title" content="{html_escape(title)}">
<meta name="twitter:description" content="{html_escape(description)}">
<meta name="twitter:image" content="{img_url}">
<meta name="twitter:image:alt" content="{html_escape(image_alt)}">
<meta name="theme-color" content="#0b1220">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Ccircle cx='16' cy='16' r='14' fill='%232E5E3A'/%3E%3Ccircle cx='16' cy='14' r='6' fill='%23ff5a1f'/%3E%3Crect x='14.5' y='19' width='3' height='8' rx='1.5' fill='%23fff'/%3E%3C/svg%3E">
<link rel="stylesheet" href="/css/chemical-pages.css">
</head><body><div class="wrap">
{extra_head}
<header class="top"><a class="brand" href="/?state=ca">SPRAYMAP</a><nav><a href="/chemicals/">Chemical maps</a><a href="/states/">All state maps</a><a href="/?state=ca">Live map</a><a href="https://x.com/SprayMap">@SprayMap on X</a></nav></header>
<h1>{h1}</h1><p class="sub">{sub}</p>
{usgs_note}
<div id="county-banner" class="county-banner" hidden></div>
{('<div class="layout figures-only">' if not show_map else '<div class="layout"><figure class="map">' + svg + '<div class="hint">Click a county or use the lookup. Add ?county=Name to highlight it.</div>' + legend + '</figure>')}
<aside class="panel">
{panel}
</aside></div>
{after_layout + chr(10) if after_layout else ""}<p class="sources">{source_note}</p>
<footer>SprayMap maps public herbicide and pesticide records. <a href="/chemicals/">Chemical maps</a> · <a href="/states/">All state maps</a> · <a href="/?state=ca">Explore the live map</a> · <a href="https://x.com/SprayMap">Follow @SprayMap on X</a></footer>
</div>
<script src="/js/chemical-map.js"></script>
</body></html>
"""


def write_html(path: Path, text: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.replace("\n", "\r\n"), encoding="utf-8")


def lookup_block():
    return """<div class="lookup"><h2>Look up a county</h2>
<form id="county-form"><label for="county-input">County name or FIPS</label>
<input id="county-input" name="county" type="search" placeholder="County name" autocomplete="off">
<label for="county-select" style="margin-top:8px">Or choose from the list</label>
<select id="county-select"></select>
<button class="btn secondary" type="submit" style="margin-top:10px;width:100%;cursor:pointer">Show county</button>
</form><div id="county-hit"></div></div>"""


def main():
    CACHE.mkdir(parents=True, exist_ok=True)
    names = load_county_names()
    shapes_all = load_shapes()
    shapes_by_state = defaultdict(list)
    national_shapes = []
    for geoid, st, rings in shapes_all:
        if st in ("02", "15", "60", "66", "69", "72", "78"):
            continue
        shapes_by_state[st].append((geoid, rings))
        national_shapes.append((geoid, rings))

    usgs_rows = load_usgs()
    county, state_year = aggregate_usgs(usgs_rows)
    recon = reconcile(state_year)
    print("reconcile compared", recon["compared"], "mismatches", len(recon["mismatches"]))
    if recon["mismatches"]:
        print("first mismatches", recon["mismatches"][:8])

    ca_totals, ca_salts = load_ca_pur()
    ca_fips = ca_county_fips(names)

    # state-chem summaries for USGS, excluding California (PUR pages instead)
    live_state = []  # (abbr, slug)
    skipped = []
    state_sum = {}
    for st, abbr in FIPS_TO_ABBR.items():
        if abbr == "CA":
            continue
        for slug, chem_name, _ in CHEMS:
            years = sorted({y for (s, c, y) in state_year if s == st and c == slug})
            if not years:
                skipped.append({"state": abbr, "chem": slug, "reason": "no USGS county rows"})
                continue
            low = sum(state_year[(st, slug, y)]["low"] for y in years)
            high = sum(state_year[(st, slug, y)]["high"] for y in years)
            missing = sum(state_year[(st, slug, y)]["missing_low"] for y in years)
            latest = years[-1]
            latest_low = state_year[(st, slug, latest)]["low"]
            latest_high = state_year[(st, slug, latest)]["high"]
            latest_missing = state_year[(st, slug, latest)]["missing_low"]
            counties_n = sum(1 for (geoid, c) in county if c == slug and geoid.startswith(st))
            rec = {
                "years": years, "low": low, "high": high, "missing_low": missing,
                "latest": latest, "latest_low": latest_low, "latest_high": latest_high,
                "latest_missing": latest_missing, "counties": counties_n,
            }
            state_sum[(abbr, slug)] = rec
            if high < MIN_HIGH_LB:
                skipped.append({"state": abbr, "chem": slug, "reason": f"negligible high estimate {round(high)} lb", "high_lb": round(high)})
            else:
                live_state.append((abbr, slug))

    live_ca = []
    ca_sum = {}
    for slug, chem_name, _ in CHEMS:
        counties = ca_totals.get(slug, {})
        total = sum(sum(years.values()) for years in counties.values())
        latest = 2025
        latest_total = sum(years.get(latest, 0.0) for years in counties.values())
        rec = {"total": total, "latest": latest, "latest_total": latest_total, "counties": sum(1 for c, ys in counties.items() if sum(ys.values()) > 0), "years": [2020, 2021, 2022, 2023, 2024, 2025]}
        ca_sum[slug] = rec
        if total < MIN_HIGH_LB:
            skipped.append({"state": "CA", "chem": slug, "reason": f"negligible reported use {round(total)} lb"})
        else:
            live_ca.append(slug)

    # national summaries from USGS county file, including California USGS estimates
    national = {}
    for slug, chem_name, _ in CHEMS:
        years = sorted({y for (s, c, y) in state_year if c == slug})
        low = sum(state_year[(s, slug, y)]["low"] for (s, c, y) in state_year if c == slug)
        high = sum(state_year[(s, slug, y)]["high"] for (s, c, y) in state_year if c == slug)
        missing = sum(state_year[(s, slug, y)]["missing_low"] for (s, c, y) in state_year if c == slug)
        latest = years[-1]
        latest_low = sum(state_year[(s, slug, y)]["low"] for (s, c, y) in state_year if c == slug and y == latest)
        latest_high = sum(state_year[(s, slug, y)]["high"] for (s, c, y) in state_year if c == slug and y == latest)
        national[slug] = {
            "years": years, "low": low, "high": high, "missing_low": missing,
            "latest": latest, "latest_low": latest_low, "latest_high": latest_high,
        }

    # render + pages
    pages = []
    index_counties = {}
    states_meta = {}

    # county index for USGS states including CA USGS? National lookup uses USGS counties.
    for st, abbr in FIPS_TO_ABBR.items():
        st_names = {}
        for geoid, name in names.items():
            if geoid.startswith(st):
                st_names[geoid[2:]] = name
        states_meta[abbr] = {"fips": st, "name": STATE_NAMES[abbr], "slug": STATE_SLUGS[abbr]}
        block = {"fips": st, "names": st_names}
        for slug, chem_name, _ in CHEMS:
            chem_block = {}
            for geoid, cname in ((g, names.get(g, g)) for g in st_names):
                rec = county.get((st + geoid, slug))
                if not rec:
                    continue
                years = sorted(rec["years"])
                latest = years[-1]
                latest_high = rec["years"][latest]["high"]
                chem_block[geoid] = [
                    None if rec["missing_low_years"] == rec["years_with_high"] else round(rec["low"]),
                    round(rec["high"]),
                    years[0], years[-1],
                    rec["missing_low_years"],
                    round(latest_high),
                ]
            if chem_block:
                block[slug] = chem_block
        index_counties[abbr] = block

    ca_index = {}
    for slug in live_ca:
        chem_block = {}
        for county_name, years in ca_totals[slug].items():
            geoid = ca_fips.get(county_name) or ca_fips.get(county_name.replace(" County", ""))
            if not geoid:
                # CDPR uses uppercase county names; title() can mishandle Mc / .
                continue
            total = sum(years.values())
            if total <= 0:
                continue
            chem_block[geoid] = {"n": county_name + " County" if not county_name.endswith("County") else county_name,
                                 "lb": round(total), "latest": round(years.get(2025, 0.0)), "y0": 2020, "y1": 2025}
        ca_index[slug] = chem_block

    # fix CA county matching more carefully
    ca_name_to_fips = {}
    for geoid, name in names.items():
        if geoid.startswith("06"):
            ca_name_to_fips[re.sub(r"[^A-Z]", "", name.upper().replace(" COUNTY", ""))] = geoid
    for slug in list(ca_index):
        chem_block = {}
        for county_name, years in ca_totals[slug].items():
            key = re.sub(r"[^A-Z]", "", county_name.upper().replace(" COUNTY", ""))
            geoid = ca_name_to_fips.get(key)
            if not geoid:
                print("unmatched CA county", county_name)
                continue
            total = sum(years.values())
            if total < 0.5:
                continue
            pretty = names[geoid]
            chem_block[geoid] = {"n": pretty, "lb": round(total), "latest": round(years.get(2025, 0.0)), "y0": 2020, "y1": 2025}
        ca_index[slug] = chem_block

    available_by_state = defaultdict(set)
    for abbr, slug in live_state:
        available_by_state[abbr].add(slug)
    figures_index = ROOT / "data" / "state_figures" / "index.json"
    if figures_index.is_file():
        for item in json.loads(figures_index.read_text()).get("files", []):
            available_by_state[item["state_abbr"]].add(item["chemical"])

    print("rendering", len(live_state), "state pages,", len(live_ca), "CA pages, 8 national")

    # National pages
    for slug, chem_name, _ in CHEMS:
        rec = national[slug]
        years = rec["years"]
        year_label = years_with_prelim(years)
        values = {}
        for geoid, rings in national_shapes:
            crec = county.get((geoid, slug))
            values[geoid] = None if not crec else crec["high"]
        img_path = ROOT / "chemicals" / "maps" / f"{slug}.png"
        latest_year = rec["latest"]
        breaks = draw_preview(
            img_path, chem_name, "United States",
            year_label,
            ["USGS estimates of farm use", "Newest county data published", "Not spray records", "Source: USGS PNSP"],
            f"High est. {fmt_lb(rec['high'])}",
            [f"Low to high: {fmt_lb(rec['low'])} to {fmt_lb(rec['high'])}",
             f"{latest_year} high est. {fmt_lb(rec['latest_high'])}"],
            national_shapes, values, 37.5,
        )
        # top states
        tops = []
        for abbr, sslug in STATE_SLUGS.items():
            if abbr in ("AK", "HI"):
                continue
            st = ABBR_TO_FIPS[abbr]
            high = sum(state_year[(st, slug, y)]["high"] for y in years if (st, slug, y) in state_year)
            if high > 0:
                tops.append((high, abbr, STATE_NAMES[abbr]))
        tops.sort(reverse=True)
        top_html = "".join(
            f"<li><span>{html_escape(name)}</span><span>{fmt_lb(high)}</span></li>" for high, abbr, name in tops[:8]
        )
        avail = {s for s, _, _ in CHEMS}
        panel = f"""<div class="stat"><div class="k" style="color:#e3b341">USGS high estimate, {year_label}</div><div class="v">{fmt_lb(rec['high'])}</div><div class="n">Low estimate {fmt_lb(rec['low'])}. Agricultural use only.</div></div>
<div class="stat"><div class="k" style="color:#58a6ff">Latest year ({latest_year}{', preliminary' if latest_year >= 2018 else ''})</div><div class="v">{fmt_lb(rec['latest_high'])}</div><div class="n">Low to high {fmt_lb(rec['latest_low'])} to {fmt_lb(rec['latest_high'])}</div></div>
<div class="top3"><h2>Top states by high estimate</h2><ol>{top_html}</ol></div>
{chem_switch_html('national', slug, avail)}
{lookup_block()}
<div class="actions"><a class="btn primary" href="/chemicals/{slug}/california/">California reported use</a><a class="btn secondary" href="/states/">All state maps</a></div>
<p class="note">USGS estimates of farm use, not spray records. Blank low estimates are missing, not zero. Color classes are quantiles of counties with estimates on this map. California reported-use maps use CDPR Pesticide Use Reports and are not on this USGS color scale. Alaska and Hawaii are outside this county series.</p>"""
        svg = svg_map(national_shapes, values, 37.5, 1100, 720, min_step=2.0)
        desc = f"{chem_name} map for the United States: USGS farm-use high estimate {fmt_lb(rec['high'])}, {year_label}. County choropleth. Not spray records."
        html = page_html(
            title=f"{chem_name} farm-use map, United States | SprayMap",
            description=desc,
            canonical=f"/chemicals/{slug}/",
            image=f"/chemicals/maps/{slug}.png",
            image_alt=f"{chem_name} USGS farm-use map of the United States, {year_label}",
            h1=f"{chem_name} in the United States",
            sub=f"USGS estimates of agricultural use by county, {year_label}. Not spray records.",
            svg=svg,
            panel=panel,
            legend=legend_html(breaks),
            source_note='Source: U.S. Geological Survey Pesticide National Synthesis Project county estimates. <a href="https://water.usgs.gov/nawqa/pnsp/usage/maps/county-level/">USGS county-level maps</a>.',
            extra_head=f'<div id="chem-page" data-chem="{slug}" data-scope="national" data-source="usgs" hidden></div>',
            usgs_note=USGS_NOTE,
        )
        write_html(ROOT / "chemicals" / slug / "index.html", html)
        pages.append({
            "url": f"{SITE}/chemicals/{slug}/",
            "chem": slug, "scope": "national", "place": "United States",
            "years": year_label, "source": "USGS PNSP county estimates, agricultural use",
            "high_lb": round(rec["high"]), "low_lb": round(rec["low"]),
            "latest_year": latest_year, "latest_high_lb": round(rec["latest_high"]),
            "image": f"{SITE}/chemicals/maps/{slug}.png",
        })

    # State pages
    for abbr, slug in live_state:
        chem_name = CHEM_BY_SLUG[slug][1]
        rec = state_sum[(abbr, slug)]
        years = rec["years"]
        year_label = years_with_prelim(years)
        st = ABBR_TO_FIPS[abbr]
        values = {}
        for geoid, rings in shapes_by_state[st]:
            crec = county.get((geoid, slug))
            values[geoid] = None if not crec else crec["high"]
        img_rel = f"/states/maps/chemicals/{abbr.lower()}-{slug}.png"
        lat0 = 37.5
        breaks = draw_preview(
            ROOT / img_rel.lstrip("/"), chem_name, STATE_NAMES[abbr],
            year_label,
            ["USGS estimates of farm use", "Newest county data published", "Not spray records", "Source: USGS PNSP"],
            f"High est. {fmt_lb(rec['high'])}",
            [f"Low to high: {fmt_lb(rec['low'])} to {fmt_lb(rec['high'])}",
             f"{rec['latest']} high est. {fmt_lb(rec['latest_high'])}"],
            shapes_by_state[st], values, lat0,
        )
        tops = []
        for geoid, rings in shapes_by_state[st]:
            crec = county.get((geoid, slug))
            if crec:
                tops.append((crec["high"], names.get(geoid, geoid), geoid))
        tops.sort(reverse=True)
        top_html = "".join(
            f"<li><span>{html_escape(name)}</span><span>{fmt_lb(high)}</span></li>" for high, name, geoid in tops[:8]
        )
        state_slug = STATE_SLUGS[abbr]
        back = f"/states/{state_slug}/"
        figures_path = state_figures_relpath(slug, state_slug)
        latest_year_label = (
            f"Latest USGS year ({rec['latest']}{', preliminary' if rec['latest'] >= 2018 else ''})"
            if figures_path
            else f"Latest year ({rec['latest']}{', preliminary' if rec['latest'] >= 2018 else ''})"
        )
        panel = f"""<div class="stat"><div class="k" style="color:#e3b341">USGS high estimate, {year_label}</div><div class="v">{fmt_lb(rec['high'])}</div><div class="n">Low estimate {fmt_lb(rec['low'])} across {rec['counties']} counties with estimates. Agricultural use only.</div></div>
<div class="stat"><div class="k" style="color:#58a6ff">{latest_year_label}</div><div class="v">{fmt_lb(rec['latest_high'])}</div><div class="n">Low to high {fmt_lb(rec['latest_low'])} to {fmt_lb(rec['latest_high'])}</div></div>
<div class="top3"><h2>Top counties by high estimate</h2><ol>{top_html}</ol></div>
{chem_switch_html('state', slug, available_by_state[abbr], state_slug)}
{lookup_block()}
<div class="actions"><a class="btn primary" href="{back}">{html_escape(STATE_NAMES[abbr])} state map</a><a class="btn secondary" href="/chemicals/{slug}/">National {html_escape(chem_name)} map</a></div>
<p class="note">USGS estimates of farm use, not spray records. Blank low estimates are missing, not zero. Color classes are quantiles of counties with estimates on this map. County lookup uses the same estimates.</p>"""
        svg = svg_map(shapes_by_state[st], values, lat0)
        if figures_path:
            desc = (
                f"{chem_name} map for {STATE_NAMES[abbr]}: USGS farm-use high estimate {fmt_lb(rec['high'])}, {year_label}. "
                "Newer state-published figures are also on this page. County choropleth. Not spray records."
            )
            sub = (
                f"USGS estimates of agricultural use by county, {year_label}. "
                "Newer figures published by the state are in a separate section below. Not spray records."
            )
            extra_head = (
                f'<div id="chem-page" data-chem="{slug}" data-scope="state" data-state="{abbr}" '
                f'data-source="usgs" data-state-figures="{figures_path}" hidden></div>'
            )
            usgs_note = usgs_note_with_state_figures(rec["latest"])
            after_layout = STATE_FIGURES_SECTION
        else:
            desc = f"{chem_name} map for {STATE_NAMES[abbr]}: USGS farm-use high estimate {fmt_lb(rec['high'])}, {year_label}. County choropleth. Not spray records."
            sub = f"USGS estimates of agricultural use by county, {year_label}. Not spray records."
            extra_head = f'<div id="chem-page" data-chem="{slug}" data-scope="state" data-state="{abbr}" data-source="usgs" hidden></div>'
            usgs_note = USGS_NOTE
            after_layout = ""
        html = page_html(
            title=f"{chem_name} farm-use map, {STATE_NAMES[abbr]} | SprayMap",
            description=desc,
            canonical=f"/states/{state_slug}/chemicals/{slug}/",
            image=img_rel,
            image_alt=f"{chem_name} USGS farm-use map of {STATE_NAMES[abbr]}, {year_label}",
            h1=f"{chem_name} in {STATE_NAMES[abbr]}",
            sub=sub,
            svg=svg,
            panel=panel,
            legend=legend_html(breaks),
            source_note='Source: U.S. Geological Survey Pesticide National Synthesis Project county estimates. <a href="https://water.usgs.gov/nawqa/pnsp/usage/maps/county-level/">USGS county-level maps</a>.',
            extra_head=extra_head,
            usgs_note=usgs_note,
            after_layout=after_layout,
        )
        write_html(ROOT / "states" / state_slug / "chemicals" / slug / "index.html", html)
        pages.append({
            "url": f"{SITE}/states/{state_slug}/chemicals/{slug}/",
            "chem": slug, "scope": "state", "state": abbr, "place": STATE_NAMES[abbr],
            "years": year_label, "source": "USGS PNSP county estimates, agricultural use",
            "high_lb": round(rec["high"]), "low_lb": round(rec["low"]),
            "latest_year": rec["latest"], "latest_high_lb": round(rec["latest_high"]),
            "image": SITE + img_rel,
        })

    # California PUR pages
    ca_shapes = shapes_by_state["06"]
    for slug in live_ca:
        chem_name = CHEM_BY_SLUG[slug][1]
        rec = ca_sum[slug]
        values = {}
        county_lbs = {}
        for geoid, info in ca_index[slug].items():
            county_lbs[geoid] = info["lb"]
        for geoid, rings in ca_shapes:
            # A California county absent from the PUR chemical subtotals has no reported
            # pounds of this active ingredient in that file, which is zero reported use.
            values[geoid] = county_lbs.get(geoid, 0)
        img_rel = f"/chemicals/maps/ca-{slug}.png"
        breaks = draw_preview(
            ROOT / img_rel.lstrip("/"), chem_name, "California",
            "2020–2025 reported use",
            ["CDPR Pesticide Use Reports", "Salts of the same AI combined", "Reported use, not USGS estimates", "Source: CDPR PUR"],
            f"{fmt_lb(rec['total'])} reported",
            [f"2025: {fmt_lb(rec['latest_total'])}", f"{rec['counties']} counties with reported use"],
            ca_shapes, values, 37.5,
        )
        tops = sorted(((info["lb"], info["n"], geoid) for geoid, info in ca_index[slug].items()), reverse=True)
        top_html = "".join(
            f"<li><span>{html_escape(name)}</span><span>{fmt_lb(lb)}</span></li>" for lb, name, geoid in tops[:8]
        )
        panel = f"""<div class="stat"><div class="k" style="color:#e3b341">CDPR reported use, 2020–2025</div><div class="v">{fmt_lb(rec['total'])}</div><div class="n">{rec['counties']} counties. Salts and related forms of this active ingredient are combined.</div></div>
<div class="stat"><div class="k" style="color:#58a6ff">Latest year (2025)</div><div class="v">{fmt_lb(rec['latest_total'])}</div><div class="n">2025 county totals from CDPR statewide PUR data released on public records request #26-1234.</div></div>
<div class="top3"><h2>Top counties by reported pounds</h2><ol>{top_html}</ol></div>
{chem_switch_html('california', slug, set(live_ca))}
{lookup_block()}
<div class="actions"><a class="btn primary" href="/?state=ca">California live map</a><a class="btn secondary" href="/chemicals/{slug}/">National {html_escape(chem_name)} USGS map</a></div>
<p class="note">These figures are CDPR reported use, not USGS farm-use estimates. They are not on the USGS color scale. Color classes are quantiles of counties with reported use on this map. Combined names: {html_escape('; '.join(sorted(ca_salts[slug])))}.</p>"""
        svg = svg_map(ca_shapes, values, 37.5)
        desc = f"{chem_name} map for California: CDPR reported use {fmt_lb(rec['total'])}, 2020–2025. County choropleth of Pesticide Use Reports."
        html = page_html(
            title=f"{chem_name} reported-use map, California | SprayMap",
            description=desc,
            canonical=f"/chemicals/{slug}/california/",
            image=img_rel,
            image_alt=f"{chem_name} CDPR reported-use map of California, 2020-2025",
            h1=f"{chem_name} in California",
            sub="CDPR Pesticide Use Report pounds by county, 2020–2025. Reported use.",
            svg=svg,
            panel=panel,
            legend=legend_html(breaks, missing_label="No reported use"),
            source_note='Source: California Department of Pesticide Regulation, Pesticide Use Report county chemical subtotals, 2020–2024, from the <a href="https://files.cdpr.ca.gov/pub/outgoing/pur/data/">CDPR PUR archive</a>. 2025 county totals are summed from CDPR statewide 2025 Pesticide Use Report data released on public records request #26-1234.',
            extra_head=f'<div id="chem-page" data-chem="{slug}" data-scope="california" data-state="CA" data-source="cdpr" hidden></div>',
        )
        write_html(ROOT / "chemicals" / slug / "california" / "index.html", html)
        pages.append({
            "url": f"{SITE}/chemicals/{slug}/california/",
            "chem": slug, "scope": "california", "state": "CA", "place": "California",
            "years": "2020-2025", "source": "CDPR Pesticide Use Reports, reported use; 2025 from statewide PUR data released on public records request #26-1234",
            "lb": round(rec["total"]), "latest_year": 2025, "latest_lb": round(rec["latest_total"]),
            "image": SITE + img_rel,
        })

    # chemicals hub
    hub_items = []
    for slug, chem_name, _ in CHEMS:
        rec = national[slug]
        hub_items.append(
            f'<a class="btn secondary" href="/chemicals/{slug}/">{html_escape(chem_name)} · USGS {fmt_lb(rec["high"])} · 2013–{rec["latest"]}</a>'
        )
    hub = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>Chemical herbicide maps | SprayMap</title>
<meta name="description" content="Shareable maps of atrazine, glyphosate, 2,4-D, paraquat, dicamba, glufosinate, triclopyr and simazine, by county.">
<link rel="canonical" href="{SITE}/chemicals/">
<meta property="og:title" content="Chemical herbicide maps | SprayMap">
<meta property="og:image" content="{SITE}/chemicals/maps/glyphosate.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{SITE}/chemicals/maps/glyphosate.png">
<link rel="stylesheet" href="/css/chemical-pages.css">
</head><body><div class="wrap">
<header class="top"><a class="brand" href="/?state=ca">SPRAYMAP</a><nav><a href="/states/">All state maps</a><a href="/?state=ca">Live map</a></nav></header>
<h1>Chemical maps</h1>
<p class="sub">One map per herbicide. Outside California the figures are USGS estimates of farm use, not spray records. California maps use CDPR reported use.</p>
<div class="actions">{''.join(hub_items)}</div>
<p class="note">Each chemical page has its own preview image naming the chemical, place, years and source. California reported-use maps: <a href="/chemicals/atrazine/california/">atrazine</a>, <a href="/chemicals/glyphosate/california/">glyphosate</a>, <a href="/chemicals/2-4-d/california/">2,4-D</a>, <a href="/chemicals/paraquat/california/">paraquat</a>, <a href="/chemicals/dicamba/california/">dicamba</a>, <a href="/chemicals/glufosinate/california/">glufosinate</a>, <a href="/chemicals/triclopyr/california/">triclopyr</a>, <a href="/chemicals/simazine/california/">simazine</a>.</p>
</div></body></html>
"""
    write_html(ROOT / "chemicals" / "index.html", hub)

    index = {
        "about": "Live chemical-map URLs and compact county figures for SprayMap replies. USGS figures are farm-use estimates in pounds, not spray records. Blank USGS low estimates are missing, not zero. California figures are CDPR reported-use pounds.",
        "county_array": {
            "usgs": "Each USGS county value is [low_lb, high_lb, first_year, last_year, missing_low_years, latest_year_high_lb]. low_lb is null when every year for that county is missing a low estimate. missing_low_years counts years whose low estimate is blank. County keys are 3-digit county FIPS; names are in counties.<ST>.names.",
            "california": "Each California county value is {n: county name, lb: reported pounds summed 2020-2025, latest: 2025 pounds, y0: 2020, y1: 2025}. Keys are 5-digit county FIPS.",
        },
        "generated": "2026-12-29",
        "kg_to_lb": KG_TO_LB,
        "usgs_years": {"final": [2013, 2014, 2015, 2016, 2017], "preliminary": [2018, 2019], "paraquat_glufosinate_end": 2018},
        "skip_rule": f"USGS state-chemical map pages are omitted when there are no county rows or the high estimate is under {MIN_HIGH_LB} lb. A figures-only page is still published when the state has newer published figures for that chemical.",
        "reconcile_farm_use_estimates": {
            "compared_state_years": recon["compared"],
            "mismatches": len(recon["mismatches"]),
            "note": "County kilograms converted with 2.20462262 and summed by state and year match data/farm_use_estimates.json for atrazine, paraquat, dicamba and 2,4-D after rounding to the nearest pound. Missing low estimates add nothing to the low sum, so the numeric low totals match the committed file, which filled blanks with zero when summing. Those county-years remain missing, not zero.",
        },
        "pages": pages,
        "skipped": skipped,
        "states": states_meta,
        "counties": index_counties,
        "california": ca_index,
        "page_count": len(pages),
    }
    for item in write_figures_only_pages():
        data = json.loads((ROOT / item["path"]).read_text())
        years = []
        for kind in data.get("kinds", {}).values():
            years.extend(int(entry["year"]) for entry in kind.get("statewide") or [])
        year_label = f"{min(years)}-{max(years)}" if years and min(years) != max(years) else (str(years[0]) if years else "")
        pages.append({
            "url": f"{SITE}/states/{item['state']}/chemicals/{item['chemical']}/",
            "chem": item["chemical"], "scope": "state", "state": item["state_abbr"],
            "place": STATE_NAMES[item["state_abbr"]],
            "years": year_label,
            "source": "State-published figures, not USGS estimates and not spray totals",
            "latest_year": max(years) if years else None,
            "figures_only": True,
        })
        skipped[:] = [row for row in skipped if not (row.get("state") == item["state_abbr"] and row.get("chem") == item["chemical"])]
    index["pages"] = pages
    index["skipped"] = skipped
    index["page_count"] = len(pages)
    (ROOT / "data" / "chemical_links_index.json").write_text(json.dumps(index, separators=(",", ":"), ensure_ascii=False) + "\n")
    print("pages", len(pages), "skipped", len(skipped))
    print("index bytes", (ROOT / "data" / "chemical_links_index.json").stat().st_size)


if __name__ == "__main__":
    main()
