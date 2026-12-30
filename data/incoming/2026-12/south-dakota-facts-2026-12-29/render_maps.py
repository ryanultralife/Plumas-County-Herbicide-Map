#!/usr/bin/env python3
"""Render states/maps/mo.png (1540x946), following render_ny_ia_maps.py.
Run from this folder: python3 render_mo_map.py
Inputs: shp_poly.py, counties_cb/cb_2023_us_county_20m, glyph_all.json, pts_sr.json, pts_usfs.json."""
import json, math, os, sys
from shp_poly import read_polys
from PIL import Image, ImageDraw, ImageFont
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MplPolygon
from matplotlib.collections import PatchCollection
from matplotlib.colors import LinearSegmentedColormap

W, H = 1540, 946
BG = "#0b1220"; CARD_BG = "#111a2b"; CARD_BORDER = "#1f2a3d"
CMAP = LinearSegmentedColormap.from_list("spraymap", ["#12263f", "#1e3d5f", "#3a5a75", "#8f541c", "#d95616", "#f04438"], N=256)

glyph = json.load(open("glyph_all.json"))
pts = json.load(open("pts_sr.json"))
usfs = json.load(open("pts_usfs.json"))

def fmt_lbs(v):
    if v >= 1e6: return f"{v/1e6:.2f}M lbs"
    if v >= 1e3: return f"{v/1e3:.1f}K lbs"
    return f"{v:.0f} lbs"

def get_font(bold=False, size=16):
    paths = ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]
    for p in paths:
        if os.path.exists(p): return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def wrap(draw, text, font, max_w):
    lines, cur = [], ""
    for w in text.split():
        test = (cur + " " + w).strip()
        if draw.textbbox((0, 0), test, font=font)[2] <= max_w: cur = test
        else:
            if cur: lines.append(cur)
            cur = w
    if cur: lines.append(cur)
    return lines

def render(cfg):
    est_map = {x["state_fips"] + x["county_fips"]: float(x["kg"]) * 2.20462 for x in glyph if x["state_fips"] == cfg["fips"]}
    st_feats = []
    for rec, rings in read_polys("counties_cb/cb_2023_us_county_20m"):
        if rec["STATEFP"] == cfg["fips"]:
            st_feats.append((cfg["fips"] + rec["COUNTYFP"], rings))
    all_lons, all_lats = [], []
    for _, g in st_feats:
        for ring in g:
            for pt in ring:
                all_lons.append(pt[0]); all_lats.append(pt[1])
    min_lon, max_lon = min(all_lons), max(all_lons)
    min_lat, max_lat = min(all_lats), max(all_lats)
    cos_lat = math.cos(math.radians((min_lat + max_lat) / 2.0))
    map_w, map_h, dpi = 980, 770, 100
    fig = plt.figure(figsize=(map_w / dpi, map_h / dpi), dpi=dpi, facecolor=BG)
    ax = fig.add_axes([0.03, 0.03, 0.94, 0.94], facecolor=BG)
    patches, vals = [], []
    for fips5, g in st_feats:
        v = est_map.get(fips5, 0.0)
        for ring in g:
            patches.append(MplPolygon([(pt[0] * cos_lat, pt[1]) for pt in ring], closed=True)); vals.append(v)
    pos_vals = [v for v in vals if v > 0]
    vmin, vmax = min(pos_vals), max(pos_vals)
    log_min, log_max = math.log10(max(vmin, 1.0)), math.log10(max(vmax, vmin + 1.0))
    colors = []
    for v in vals:
        if v <= 0: colors.append("#2a3444")
        else:
            t = (math.log10(max(v, 1.0)) - log_min) / max(log_max - log_min, 1e-6)
            colors.append(CMAP(max(0.0, min(1.0, t))))
    ax.add_collection(PatchCollection(patches, facecolors=colors, edgecolors="#0b1220", linewidths=0.9, zorder=2))
    for layer in cfg["layers"]:
        P = layer["pts"]
        sz = layer.get("size") or (72 if len(P) < 60 else (46 if len(P) < 500 else 32))
        ax.scatter([p[0] * cos_lat for p in P], [p[1] for p in P], s=sz, c=layer["color"],
                   edgecolors=layer.get("edge", "#0b1220"), linewidths=0.8, alpha=0.92, zorder=layer.get("z", 5),
                   marker=layer.get("marker", "o"))
        print(cfg["abbr"], layer["label"], len(P))
    pad_x = (max_lon - min_lon) * cos_lat * 0.04
    pad_y = (max_lat - min_lat) * 0.04
    ax.set_xlim(min_lon * cos_lat - pad_x, max_lon * cos_lat + pad_x)
    ax.set_ylim(min_lat - pad_y, max_lat + pad_y)
    ax.set_aspect("equal", adjustable="box")
    ax.axis("off")
    tmp = f"map_{cfg['abbr']}.png"
    fig.savefig(tmp, dpi=dpi, facecolor=BG)
    plt.close(fig)

    img = Image.new("RGBA", (W, H), BG)
    img.paste(Image.open(tmp).convert("RGBA"), (24, 54))
    draw = ImageDraw.Draw(img)
    cb_x, cb_y, cb_w, cb_h = 74, 868, 526, 18
    draw.text((cb_x, cb_y - 26), "USGS Agricultural Glyphosate by County (2013-2019 High Est.)", fill="#c9d1d9", font=get_font(False, 16))
    for i in range(cb_w):
        c = tuple(int(255 * ch) for ch in CMAP(i / max(cb_w - 1, 1))[:3]) + (255,)
        draw.line([(cb_x + i, cb_y), (cb_x + i, cb_y + cb_h)], fill=c)
    f_cb_tick = get_font(False, 13)
    for frac in (0.0, 1/3, 2/3, 1.0):
        lbl = fmt_lbs(vmin if frac == 0.0 else 10 ** (log_min + (log_max - log_min) * frac))
        tx = cb_x + int(frac * cb_w)
        bb = draw.textbbox((0, 0), lbl, font=f_cb_tick)
        if frac == 1.0: tx -= (bb[2] - bb[0])
        elif frac > 0: tx -= (bb[2] - bb[0]) // 2
        draw.text((tx, cb_y + cb_h + 6), lbl, fill="#8b949e", font=f_cb_tick)
    draw.text((38, 916), cfg["footer"], fill="#6e7681", font=get_font(False, 12))

    cx1, cy1, cx2, cy2 = 1022, 56, 1502, 896
    draw.rounded_rectangle([cx1, cy1, cx2, cy2], radius=16, fill=CARD_BG, outline=CARD_BORDER, width=2)
    px = cx1 + 30
    draw.rounded_rectangle([px, cy1 + 30, px + 148, cy1 + 68], radius=8, fill="#12351f", outline="#238636", width=2)
    draw.text((px + 26, cy1 + 40), "SPRAYMAP", fill="#3fb950", font=get_font(True, 16))
    dom = "spraymapca.org"; f_dom = get_font(False, 15)
    db = draw.textbbox((0, 0), dom, font=f_dom)
    draw.text((cx2 - 30 - (db[2] - db[0]), cy1 + 41), dom, fill="#8b949e", font=f_dom)
    y = cy1 + 98
    draw.text((px, y), cfg["name"], fill="#f0f6fc", font=get_font(True, 36)); y += 46
    draw.text((px, y), "Public Herbicide & Pesticide Spray Map", fill="#8b949e", font=get_font(False, 15)); y += 38
    draw.line([(px, y), (cx2 - 30, y)], fill=CARD_BORDER, width=1); y += 18
    draw.text((px, y), "USGS GLYPHOSATE (2013-2019 HIGH EST.)", fill="#e3b341", font=get_font(True, 13)); y += 22
    draw.text((px, y), cfg["usgs"], fill="#f0f6fc", font=get_font(True, 28)); y += 36
    draw.text((px, y), cfg["usgs_sub"], fill="#8b949e", font=get_font(False, 13)); y += 30
    max_w = (cx2 - 30) - px
    f_sub = get_font(False, 13)
    for block in cfg["blocks"]:
        draw.text((px, y), block["k"], fill=block["color"], font=get_font(True, 13)); y += 22
        draw.text((px, y), block["v"], fill="#f0f6fc", font=get_font(True, 26)); y += 34
        for ln in wrap(draw, block["sub"], f_sub, max_w):
            draw.text((px, y), ln, fill="#8b949e", font=f_sub); y += 18
        y += 14
    draw.line([(px, y), (cx2 - 30, y)], fill=CARD_BORDER, width=1); y += 16
    draw.text((px, y), "TOP COUNTIES BY GLYPHOSATE (2013-2019)", fill="#8b949e", font=get_font(True, 13)); y += 26
    f_row = get_font(False, 15); f_row_b = get_font(True, 15)
    for i, (cname, cval) in enumerate(cfg["top"], 1):
        draw.text((px, y), f"{i}. {cname}", fill="#c9d1d9", font=f_row)
        vb = draw.textbbox((0, 0), cval, font=f_row_b)
        draw.text((cx2 - 30 - (vb[2] - vb[0]), y), cval, fill="#e3b341", font=f_row_b)
        y += 28
    ly = cy2 - 30 - 24 - 26 * len(cfg["legend"])
    draw.line([(px, ly - 16), (cx2 - 30, ly - 16)], fill=CARD_BORDER, width=1)
    draw.text((px, ly), "MAP LAYERS", fill="#8b949e", font=get_font(True, 13)); ly += 24
    f_leg = get_font(False, 14)
    for col, lbl in cfg["legend"]:
        draw.ellipse([px, ly + 3, px + 12, ly + 15], fill=col)
        draw.text((px + 22, ly), lbl, fill="#c9d1d9", font=f_leg); ly += 26
    img.save(cfg["out"], "PNG")
    print("saved", cfg["out"], img.size)

def sr(state, keys):
    return [(float(p["lon"]), float(p["lat"])) for p in pts if p["state_abbr"] == state and p["source_key"] in keys]


def green(state, keys):
    return sr(state, keys) + [(float(p["lon"]), float(p["lat"])) for p in usfs if p["state_abbr"] == state]

render({
    "abbr": "sd", "fips": "46", "name": "South Dakota", "out": "sd.png",
    "usgs": "112.66M lbs", "usgs_sub": "Across 66 counties",
    "layers": [
        {"pts": sr("SD", {"sd_sioux_falls_mosquito_spray", "sd_doi_fuels_chemical"}), "color": "#58a6ff", "label": "blue", "z": 5},
        {"pts": green("SD", {"sd_usfs_facts_chem_completed_pre2020"}), "color": "#3fb950", "label": "USFS", "z": 4},
    ],
    "blocks": [
        {"k": "MUNICIPAL / DOI PUBLIC RECORDS", "color": "#58a6ff", "v": "442 records",
         "sub": "City of Sioux Falls mosquito spray treatments; BIA/BLM chemical fuels treatments (2013-2026)"},
        {"k": "USFS NATIONAL FORESTS (FY1989-2026)", "color": "#3fb950", "v": "4,475 chemical treatments",
         "sub": "249,331.9 cumulative reported acres, including repeat treatments"},
    ],
    "top": [("Brown County", "6.75M lbs"), ("Spink County", "6.07M lbs"), ("Beadle County", "4.83M lbs")],
    "legend": [("#58a6ff", "Municipal / DOI Records"), ("#3fb950", "USFS Chemical Treatments (FY1989-2026)"),
               ("#e55317", "County Glyphosate Intensity (USGS)")],
    "footer": "Sources: USGS PNSP (2013-2019) | City of Sioux Falls Mosquito Control | DOI NIFC IFT (BIA/BLM) | USFS FACTS (FY1989-2026) | spraymapca.org",
})

render({
    "abbr": "az", "fips": "04", "name": "Arizona", "out": "az.png",
    "usgs": "4.11M lbs", "usgs_sub": "Across 15 counties",
    "layers": [
        {"pts": sr("AZ", {"az_tucson_chemical_weed_contracts", "az_doi_fuels_chemical"}), "color": "#58a6ff", "label": "blue", "z": 5},
        {"pts": green("AZ", {"az_usfs_facts_chem_completed_pre2020"}), "color": "#3fb950", "label": "USFS", "z": 4},
    ],
    "blocks": [
        {"k": "STATE / LOCAL / FEDERAL PUBLIC RECORDS", "color": "#58a6ff", "v": "568 records",
         "sub": "City of Tucson Chemical & Weed Control Contracts (277; 2010); DOI BLM, NPS & FWS chemical fuels treatments (291; 2008-2027)"},
        {"k": "USFS NATIONAL FORESTS (FY2006-2027)", "color": "#3fb950", "v": "3,625 chemical treatments",
         "sub": "90,458.5 cumulative reported acres, including repeat treatments"},
    ],
    "top": [("Pinal County", "1.54M lbs"), ("Maricopa County", "624.9K lbs"), ("Yuma County", "438.1K lbs")],
    "legend": [("#58a6ff", "State / Local / Federal Records"), ("#3fb950", "USFS Chemical Treatments (FY2006-2027)"),
               ("#e55317", "County Glyphosate Intensity (USGS)")],
    "footer": "Sources: USGS PNSP (2013-2019) | City of Tucson Chemical & Weed Control | DOI NIFC IFT | USFS FACTS (FY2006-2027) | spraymapca.org",
})

render({
    "abbr": "nh", "fips": "33", "name": "New Hampshire", "out": "nh.png",
    "usgs": "71.7K lbs", "usgs_sub": "Across 10 counties",
    "layers": [
        {"pts": sr("NH", {"nh_durham_public_works_spray"}), "color": "#58a6ff", "label": "blue", "z": 5},
        {"pts": green("NH", {"nh_usfs_facts_chem_completed_pre2020"}), "color": "#3fb950", "label": "USFS", "z": 4},
    ],
    "blocks": [
        {"k": "LOCAL PUBLIC RECORDS", "color": "#58a6ff", "v": "234 records",
         "sub": "Town of Durham Public Works Herbicide Spray Areas (2024-2026)"},
        {"k": "USFS NATIONAL FORESTS (FY2007-2026)", "color": "#3fb950", "v": "698 chemical treatments",
         "sub": "1,753.1 cumulative reported acres, including repeat treatments"},
    ],
    "top": [("Merrimack County", "14.6K lbs"), ("Grafton County", "12.8K lbs"), ("Sullivan County", "12.7K lbs")],
    "legend": [("#58a6ff", "Local Public Records"), ("#3fb950", "USFS Chemical Treatments (FY2007-2026)"),
               ("#e55317", "County Glyphosate Intensity (USGS)")],
    "footer": "Sources: USGS PNSP (2013-2019) | Town of Durham NH Public Works | USFS FACTS (FY2007-2026) | spraymapca.org",
})

render({
    "abbr": "ky", "fips": "21", "name": "Kentucky", "out": "ky.png",
    "usgs": "35.07M lbs", "usgs_sub": "Across 120 counties",
    "layers": [
        {"pts": sr("KY", {"ky_louisville_mosquito_pretreatment", "ky_louisville_mosquito_fogging_2016", "ky_nps_fuels_chemical", "ky_kda_mosquito_control_2026"}), "color": "#58a6ff", "label": "blue", "z": 5},
        {"pts": green("KY", {"ky_usfs_facts_chem_completed_pre2020"}), "color": "#3fb950", "label": "USFS", "z": 4},
    ],
    "blocks": [
        {"k": "STATE / LOCAL / NPS PUBLIC RECORDS", "color": "#58a6ff", "v": "371 treatments",
         "sub": "Louisville Metro Mosquito (312), KDA 2026 County Mosquito Schedule (58; 29 counties) & NPS (1)"},
        {"k": "USFS NATIONAL FORESTS (FY1966-2027)", "color": "#3fb950", "v": "1,517 chemical treatments",
         "sub": "16,987.6 cumulative reported acres, including repeat treatments"},
    ],
    "top": [("Christian County", "1.85M lbs"), ("Graves County", "1.83M lbs"), ("Henderson County", "1.68M lbs")],
    "legend": [("#58a6ff", "State / Local / NPS Records"), ("#3fb950", "USFS Chemical Treatments (FY1966-2027)"),
               ("#e55317", "County Glyphosate Intensity (USGS)")],
    "footer": "Sources: USGS PNSP (2013-2019) | Kentucky Dept. of Agriculture Mosquito Control (2026), Louisville Metro Public Health & NPS NIFC IFT | USFS FACTS (FY1966-2027) | spraymapca.org",
})
