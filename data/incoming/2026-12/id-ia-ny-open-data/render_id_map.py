#!/usr/bin/env python3
"""Render states/maps/id.png (1540x946 RGBA) for the Idaho state page."""
import json, math, os, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MplPolygon, FancyBboxPatch
from matplotlib.collections import PatchCollection
import matplotlib.colors as mcolors
from PIL import Image
from shp_poly import read_polys

HERE = os.path.dirname(os.path.abspath(__file__))
AB = "ID"; OUT = sys.argv[1]
LOCAL = ["id_isda_cwma_chemical", "id_isda_cwma_chemical_noncostshare", "id_isda_aquatic_herbicide", "id_doi_fuels_chemical", "id_isda_lpo_oden_bay_uav_clearcast_2024"]
gly = {r["county_fips"]: float(r["kg"]) * 2.20462 for r in json.load(open(os.path.join(HERE, "glyph_county.json"))) if r["state_fips"] == "16"}
cos_lat = math.cos(math.radians(45.0))
cmap = mcolors.LinearSegmentedColormap.from_list("spraymap_glyph", ["#1a2f4c", "#2d4a6e", "#6d4c2a", "#b45a1e", "#df571e", "#e6432e"])
vals = [v for v in gly.values() if v > 0]
vmin, vmax = math.log10(max(min(vals), 100)), math.log10(max(vals))
patches, colors, xs_all, ys_all = [], [], [], []
names = {}
for rec, rings in read_polys(os.path.join(HERE, "counties_cb", "cb_2023_us_county_20m")):
    if rec["STATEFP"] != "16": continue
    names[rec["COUNTYFP"]] = rec["NAME"]
    v = gly.get(rec["COUNTYFP"], 0)
    t = 0.0 if v <= 0 else max(0.0, min(1.0, (math.log10(max(v, 100)) - vmin) / (vmax - vmin)))
    for ring in rings:
        rr = [(x * cos_lat, y) for x, y in ring]
        xs_all += [p[0] for p in rr]; ys_all += [p[1] for p in rr]
        patches.append(MplPolygon(rr, closed=True)); colors.append(cmap(t))

W, H, DPI = 1540, 946, 100
fig = plt.figure(figsize=(W / DPI, H / DPI), dpi=DPI, facecolor="#0b1220")
ax = fig.add_axes([0.015, 0.10, 0.635, 0.84], facecolor="#0b1220")
ax.set_aspect("equal"); ax.axis("off")
ax.add_collection(PatchCollection(patches, facecolors=colors, edgecolors="#0b1220", linewidths=0.8, zorder=1))
sr = json.load(open(os.path.join(HERE, "pts_sr_ID.json")))
us = json.load(open(os.path.join(HERE, "pts_usfs_ID.json")))
blm = json.load(open(os.path.join(HERE, "pts_blm_ID.json")))
def draw(rs, color, marker, z, size):
    ax.scatter([float(r["lon"]) * cos_lat for r in rs], [float(r["lat"]) for r in rs], s=size, c=color, marker=marker, alpha=0.85, linewidths=0, zorder=z)
draw([r for r in sr if r["source_key"] in LOCAL], "#58a6ff", "o", 3, 7)
draw(us, "#3fb950", "s", 4, 10)
draw(blm, "#a371f7", "D", 5, 12)
pad_x = (max(xs_all) - min(xs_all)) * 0.03; pad_y = (max(ys_all) - min(ys_all)) * 0.05
ax.set_xlim(min(xs_all) - pad_x, max(xs_all) + pad_x); ax.set_ylim(min(ys_all) - pad_y, max(ys_all) + pad_y)

def fmt(v):
    return f"{v/1e6:.1f}M lbs" if v >= 1e6 else (f"{v/1e3:.1f}K lbs" if v >= 1e3 else f"{v:.0f} lbs")
cax = fig.add_axes([0.048, 0.052, 0.343, 0.018])
cax.imshow([[i / 255.0 for i in range(256)]], aspect="auto", cmap=cmap)
cax.set_xticks([]); cax.set_yticks([])
for sp in cax.spines.values(): sp.set_visible(False)
fig.text(0.048, 0.076, "USGS Agricultural Glyphosate by County (2013-2019 High Est.)", color="#c9d1d9", fontsize=10.5)
for i, xx in enumerate([0.048, 0.14, 0.228, 0.365]):
    v = 10 ** (vmin + (vmax - vmin) * i / 3)
    fig.text(xx, 0.034, fmt(v), color="#8b949e", fontsize=9)
fig.text(0.015, 0.012, "Sources: USGS PNSP (2013\u20132019)  |  ISDA CWMA & Aquatic  |  DOI NIFC IFT  |  USFS FACTS (FY2020\u20132027)  |  BLM VTRT  |  spraymapca.org", color="#8b949e", fontsize=8.2)

card = fig.add_axes([0.662, 0.052, 0.314, 0.896], facecolor="none")
card.set_xlim(0, 1); card.set_ylim(0, 1); card.axis("off")
card.add_patch(FancyBboxPatch((0, 0), 1, 1, boxstyle="round,pad=0,rounding_size=0.03", facecolor="#111a2b", edgecolor="#1f2a3d", linewidth=1.2))
card.add_patch(FancyBboxPatch((0.06, 0.915), 0.31, 0.045, boxstyle="round,pad=0,rounding_size=0.012", facecolor="#12351f", edgecolor="#238636", linewidth=1.0))
card.text(0.215, 0.937, "SPRAYMAP", color="#3fb950", fontsize=11.5, fontweight="bold", ha="center", va="center")
card.text(0.94, 0.937, "spraymapca.org", color="#8b949e", fontsize=10.5, ha="right", va="center")
card.text(0.06, 0.855, "Idaho", color="#e6edf3", fontsize=26, fontweight="bold", va="center")
card.text(0.06, 0.818, "Public Herbicide & Pesticide Spray Map", color="#9da7b3", fontsize=11.5, va="center")
card.text(0.06, 0.762, "USGS GLYPHOSATE (2013\u20132019 HIGH EST.)", color="#e3b341", fontsize=9.8, fontweight="bold")
card.text(0.06, 0.720, "10.74M lbs", color="#e6edf3", fontsize=21, fontweight="bold")
card.text(0.06, 0.692, "Across 44 counties", color="#9da7b3", fontsize=10)
card.text(0.06, 0.642, "STATE & DOI PUBLIC RECORDS", color="#58a6ff", fontsize=9.8, fontweight="bold")
card.text(0.06, 0.600, "9,587 records", color="#e6edf3", fontsize=21, fontweight="bold")
card.text(0.06, 0.570, "ISDA CWMA & Aquatic Herbicide; ISDA Oden Bay UAV", color="#9da7b3", fontsize=9.0)
card.text(0.06, 0.546, "USFWS/BIA Fuels (2017\u20132026)", color="#9da7b3", fontsize=9.0)
card.text(0.06, 0.490, "USFS NATIONAL FORESTS (FY2020\u20132027)", color="#3fb950", fontsize=9.8, fontweight="bold")
card.text(0.06, 0.448, "10,967 chemical treatments", color="#e6edf3", fontsize=19, fontweight="bold")
card.text(0.06, 0.420, "341.0K acres reported", color="#9da7b3", fontsize=10)
card.text(0.06, 0.372, "BLM CHEMICAL TREATMENTS", color="#a371f7", fontsize=9.8, fontweight="bold")
card.text(0.06, 0.334, "997 treatment polygons", color="#e6edf3", fontsize=19, fontweight="bold")
card.text(0.06, 0.308, "1.76M acres reported", color="#9da7b3", fontsize=10)
card.text(0.06, 0.262, "TOP COUNTIES BY GLYPHOSATE (2013\u20132019)", color="#9da7b3", fontsize=9.5, fontweight="bold")
top = sorted(gly.items(), key=lambda kv: -kv[1])[:3]
for i, (cf, v) in enumerate(top):
    yy = 0.232 - i * 0.026
    card.text(0.06, yy, f"{i+1}. {names.get(cf, cf)} County", color="#c9d1d9", fontsize=9.8, va="center")
    card.text(0.94, yy, f"{v/1e3:.1f}K lbs", color="#e3b341", fontsize=9.8, va="center", ha="right", fontweight="bold")
card.plot([0.06, 0.94], [0.165, 0.165], color="#1f2a3d", linewidth=1.0)
card.text(0.06, 0.140, "MAP LAYERS", color="#9da7b3", fontsize=9.5, fontweight="bold")
legend = [("#58a6ff", "o", "ISDA & DOI Chemical Records"), ("#3fb950", "s", "USFS Chemical Treatments (FY2020\u201327)"), ("#a371f7", "D", "BLM Chemical Treatments"), ("#df571e", "s", "County Glyphosate Intensity (USGS)")]
for i, (c, m, lab) in enumerate(legend):
    yy = 0.112 - i * 0.026
    card.scatter([0.075], [yy], s=34, c=c, marker=m)
    card.text(0.105, yy, lab, color="#c9d1d9", fontsize=9.8, va="center")
fig.savefig(OUT, dpi=DPI, facecolor=fig.get_facecolor())
im = Image.open(OUT).convert("RGBA")
if im.size != (W, H): im = im.resize((W, H))
im.save(OUT)
print(AB, im.size, im.mode)
