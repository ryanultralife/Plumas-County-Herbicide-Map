#!/usr/bin/env python3
"""Render states/maps/nv.png (1540x946 RGBA).
Usage, from a work folder: python3 render_nv_map.py OUT.png
Inputs in that folder: shp_poly.py, counties_cb/ (Census cb_2023_us_county_20m),
glyph_nv.json (staging.us_county_estimates glyphosate high kg summed by county, 2013-2019),
pts_sr_NV.json and pts_usfs_NV.json (staging points rounded to 0.001 degree)."""
import json, math, os, re, sys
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
OUT = sys.argv[1]

est_map = {x["state_fips"] + x["county_fips"]: float(x["kg"]) * 2.20462 for x in json.load(open("glyph_nv.json"))}

mi = {}
for r in json.load(open("pts_sr_NV.json")):
    mi.setdefault(r["source_key"], []).append((float(r["lon"]), float(r["lat"])))
green_extra = [(float(r["lon"]), float(r["lat"])) for r in json.load(open("pts_usfs_NV.json"))]
LOCAL = ("nv_blm_vtrt_chemical", "nv_douglas_county_weeds_herbicide", "nv_ndep_pgp_annual_use_summaries")
blue = [p for k in LOCAL for p in mi.get(k, [])]
green = green_extra
print("blue pts", len(blue), "green pts", len(green))

CMAP = LinearSegmentedColormap.from_list("spraymap", ["#12263f", "#1e3d5f", "#3a5a75", "#8f541c", "#d95616", "#f04438"], N=256)
def fmt_lbs(v):
    if v >= 1e6: return f"{v/1e6:.2f}M lbs"
    if v >= 1e3: return f"{v/1e3:.1f}K lbs"
    return f"{v:.0f} lbs"
def get_font(bold=False, size=16):
    paths = ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
             "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"]
    for p in paths:
        if os.path.exists(p): return ImageFont.truetype(p, size)
    return ImageFont.load_default()

st_feats = []
for rec, rings in read_polys("counties_cb/cb_2023_us_county_20m"):
    if rec["STATEFP"] == "32":
        st_feats.append(("32" + rec["COUNTYFP"], rings))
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
ax.scatter([p[0] * cos_lat for p in green], [p[1] for p in green], s=36, c="#3fb950", edgecolors="#0b1220", linewidths=0.7, alpha=0.9, zorder=4)
sz = 72 if len(blue) < 60 else (46 if len(blue) < 500 else 32)
ax.scatter([p[0] * cos_lat for p in blue], [p[1] for p in blue], s=sz, c="#58a6ff", edgecolors="#0b1220", linewidths=0.9, alpha=0.92, zorder=5)
pad_x = (max_lon - min_lon) * cos_lat * 0.04
pad_y = (max_lat - min_lat) * 0.04
ax.set_xlim(min_lon * cos_lat - pad_x, max_lon * cos_lat + pad_x)
ax.set_ylim(min_lat - pad_y, max_lat + pad_y)
ax.set_aspect("equal", adjustable="box")
ax.axis("off")
fig.savefig("map_nv.png", dpi=dpi, facecolor=BG)
plt.close(fig)

img = Image.new("RGBA", (W, H), BG)
map_img = Image.open("map_nv.png").convert("RGBA")
img.paste(map_img, (24, 54), map_img)
draw = ImageDraw.Draw(img)
cb_x, cb_y, cb_w, cb_h = 74, 868, 526, 18
draw.text((cb_x, cb_y - 26), "USGS Agricultural Glyphosate by County (2013-2019 High Est.)", fill="#c9d1d9", font=get_font(False, 16))
for i in range(cb_w):
    c = tuple(int(255 * ch) for ch in CMAP(i / max(cb_w - 1, 1))[:3]) + (255,)
    draw.line([(cb_x + i, cb_y), (cb_x + i, cb_y + cb_h)], fill=c)
f_cb_tick = get_font(False, 13)
for frac in (0.0, 0.33, 0.67, 1.0):
    lbl = fmt_lbs(10 ** (log_min + (log_max - log_min) * frac))
    tx = cb_x + int(frac * cb_w)
    bb = draw.textbbox((0, 0), lbl, font=f_cb_tick)
    if frac == 1.0: tx -= (bb[2] - bb[0])
    elif frac > 0: tx -= (bb[2] - bb[0]) // 2
    draw.text((tx, cb_y + cb_h + 6), lbl, fill="#8b949e", font=f_cb_tick)
draw.text((38, 916), "Sources: USGS PNSP (2013-2019) - BLM NV VTRT & Douglas Co. - Washoe County mosquito control via NDEP (2019-2025) - USFS FACTS (FY2020-2027) | spraymapca.org", fill="#6e7681", font=get_font(False, 12))

cx1, cy1, cx2, cy2 = 1022, 56, 1502, 896
draw.rounded_rectangle([cx1, cy1, cx2, cy2], radius=16, fill=CARD_BG, outline=CARD_BORDER, width=2)
px = cx1 + 30
draw.rounded_rectangle([px, cy1 + 30, px + 148, cy1 + 68], radius=8, fill="#12351f", outline="#238636", width=2)
draw.text((px + 26, cy1 + 40), "SPRAYMAP", fill="#3fb950", font=get_font(True, 16))
dom = "spraymapca.org"; f_dom = get_font(False, 15)
db = draw.textbbox((0, 0), dom, font=f_dom)
draw.text((cx2 - 30 - (db[2] - db[0]), cy1 + 41), dom, fill="#8b949e", font=f_dom)
y = cy1 + 98
draw.text((px, y), "Nevada", fill="#f0f6fc", font=get_font(True, 36)); y += 46
draw.text((px, y), "Public Herbicide & Pesticide Spray Map", fill="#8b949e", font=get_font(False, 15)); y += 38
draw.line([(px, y), (cx2 - 30, y)], fill=CARD_BORDER, width=1); y += 18
draw.text((px, y), "USGS GLYPHOSATE (2013-2019 HIGH EST.)", fill="#e3b341", font=get_font(True, 13)); y += 22
draw.text((px, y), "464.0K lbs", fill="#f0f6fc", font=get_font(True, 28)); y += 36
draw.text((px, y), "Across 17 counties", fill="#8b949e", font=get_font(False, 13)); y += 30

BLUE_V = "2,690 records"
BLUE_SUB = "BLM NV VTRT Chemical & Douglas Co. Weeds (1,592; 1983-2026) and Washoe County mosquito control (1,098; 2019-2025)"
draw.text((px, y), "STATE / LOCAL PUBLIC RECORDS", fill="#58a6ff", font=get_font(True, 13)); y += 22
draw.text((px, y), BLUE_V, fill="#f0f6fc", font=get_font(True, 28)); y += 36
f_sub = get_font(False, 13); max_w = (cx2 - 30) - px
lines, cur = [], ""
for w in BLUE_SUB.split():
    test = (cur + " " + w).strip()
    if draw.textbbox((0, 0), test, font=f_sub)[2] <= max_w: cur = test
    else:
        if cur: lines.append(cur)
        cur = w
if cur: lines.append(cur)
for ln in lines:
    draw.text((px, y), ln, fill="#8b949e", font=f_sub); y += 18
y += 14
draw.text((px, y), "USFS NATIONAL FORESTS (FY2020-2027)", fill="#3fb950", font=get_font(True, 13)); y += 22
draw.text((px, y), "1,293 chemical treatments", fill="#f0f6fc", font=get_font(True, 24)); y += 32
draw.text((px, y), "22.5K acres reported", fill="#8b949e", font=get_font(False, 13)); y += 28
draw.line([(px, y), (cx2 - 30, y)], fill=CARD_BORDER, width=1); y += 16
draw.text((px, y), "TOP COUNTIES BY GLYPHOSATE (2013-2019)", fill="#8b949e", font=get_font(True, 13)); y += 26
f_row = get_font(False, 15); f_row_b = get_font(True, 15)
for i, (cname, cval) in enumerate([("Humboldt County", "84.0K lbs"), ("Pershing County", "80.8K lbs"), ("Lyon County", "69.4K lbs")], 1):
    draw.text((px, y), f"{i}. {cname}", fill="#c9d1d9", font=f_row)
    vb = draw.textbbox((0, 0), cval, font=f_row_b)
    draw.text((cx2 - 30 - (vb[2] - vb[0]), y), cval, fill="#e3b341", font=f_row_b)
    y += 28
ly = cy2 - 130
draw.line([(px, ly - 16), (cx2 - 30, ly - 16)], fill=CARD_BORDER, width=1)
draw.text((px, ly), "MAP LAYERS", fill="#8b949e", font=get_font(True, 13)); ly += 24
f_leg = get_font(False, 14)
for col, lbl in [("#58a6ff", "State / Local / BLM Spray Records"), ("#3fb950", "USFS Chemical Treatments (FY20-27)"), ("#e55317", "County Glyphosate Intensity (USGS)")]:
    draw.ellipse([px, ly + 3, px + 12, ly + 15], fill=col)
    draw.text((px + 22, ly), lbl, fill="#c9d1d9", font=f_leg); ly += 26
img.save(OUT, "PNG")
print("saved png", img.size, img.mode)

