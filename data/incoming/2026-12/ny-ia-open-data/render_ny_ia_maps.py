#!/usr/bin/env python3
"""Render states/maps/ny.png and states/maps/ia.png (1540x946), following render_il_map.py.
Run from this folder: python3 render_ny_ia_maps.py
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
    ly = cy2 - 130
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

ny_green = sr("NY", {"ny_usfs_facts_chem_completed_pre2020"}) + [(float(p["lon"]), float(p["lat"])) for p in usfs if p["state_abbr"] == "NY"]
render({
    "abbr": "ny", "fips": "36", "name": "New York", "out": "ny.png",
    "usgs": "8.76M lbs", "usgs_sub": "Across 61 counties",
    "layers": [{"pts": ny_green, "color": "#3fb950", "label": "USFS", "z": 4}],
    "blocks": [
        {"k": "STATE / LOCAL PUBLIC RECORDS", "color": "#58a6ff", "v": "189 records (47 aerial)", "sub": "NYC DOHMH Mosquito Spray (2018-2023)"},
        {"k": "USFS NATIONAL FORESTS (FY2010-2024)", "color": "#3fb950", "v": "124 chemical treatments", "sub": "7,554.6 cumulative reported acres, including repeat treatments"},
    ],
    "top": [("Livingston County", "550.4K lbs"), ("Genesee County", "492.9K lbs"), ("Ontario County", "475.3K lbs")],
    "legend": [("#3fb950", "USFS Chemical Treatments (FY2010-2024)"), ("#e55317", "County Glyphosate Intensity (USGS)")],
    "footer": "Sources: USGS PNSP (2013-2019) - USFS FACTS (FY2010-2024) - NYC DOHMH Mosquito Spray (2018-2023) | Verified public records via spraymapca.org",
})

ia_blue = sr("IA", {"ia_franklin_county_vegetation_management_spray_points", "ia_dot_weed_spray_locations", "ia_fws_fuels_chemical", "ia_dnr_aquatic_chemical_treatments"})
ia_hoover = sr("IA", {"ia_johnson_county_hoover_trail_herbicide_areas"})
render({
    "abbr": "ia", "fips": "19", "name": "Iowa", "out": "ia.png",
    "usgs": "168.81M lbs", "usgs_sub": "Across 99 counties",
    "layers": [
        {"pts": ia_hoover, "color": "#f0883e", "label": "Hoover", "z": 4, "size": 28},
        {"pts": ia_blue, "color": "#58a6ff", "label": "blue", "z": 5},
    ],
    "blocks": [
        {"k": "STATE / FEDERAL / LOCAL PUBLIC RECORDS", "color": "#58a6ff", "v": "911 records",
         "sub": "Franklin Co. roadside spray points (739), Hoover Trail herbicide areas (102), Iowa DOT weed spray (51), USFWS chemical fuels (15) & IA DNR (4)"},
    ],
    "top": [("Kossuth County", "3.70M lbs"), ("Pottawattamie County", "3.23M lbs"), ("Plymouth County", "3.07M lbs")],
    "legend": [("#58a6ff", "Iowa DOT, DNR, USFWS & Franklin County spray records"), ("#f0883e", "Hoover Trail herbicide areas (Johnson Co.)"), ("#e55317", "County glyphosate intensity (USGS)")],
    "footer": "Sources: USGS PNSP (2013-2019) | Franklin County, Iowa DOT weed spray, Hoover Trail herbicide areas, Iowa DNR aquatic & USFWS NIFC IFT | spraymapca.org",
})
