#!/usr/bin/env python3
"""Render states/maps/<abbr>.png (1540x946 RGBA) for TN, AL and AR state pages.
Usage: render_state_maps.py <abbr> <out.png>
Inputs (same folder): counties_cb/ (Census cartographic county boundaries), glyph_county.json
(staging.us_county_estimates glyphosate high kg by county), pts_sr_<ST>.json and pts_usfs_<ST>.json
(staging points rounded to 0.001 degree)."""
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
AB = sys.argv[1].upper(); OUT = sys.argv[2]
CFG = {
 "NC": dict(fp="37", name="North Carolina", gly="32.87M lbs", ncos="Across 100 counties",
   s2=("STATE / LOCAL PUBLIC RECORDS", "9,214 records", ["NCDA&CS spongy moth & HWA chemical treatments: 536", "NPS Great Smoky Mtns NC-side ash / EAB treatments: 1,256", "NPS Great Smoky Mtns NC-side HWA treatments: 7,422"]),
   s3=("USFS NATIONAL FORESTS (FY2020–2026)", "796 chemical treatments", "10.3K acres reported"),
   legend=[("#58a6ff", "o", "State / Local Spray Records"), ("#3fb950", "s", "USFS Chemical Treatments (FY2020–2026)"), ("#df571e", "s", "County Glyphosate Intensity (USGS)")],
   src="Sources: USGS PNSP (2013–2019)  |  NCDA&CS Spongy Moth & HWA  |  NPS GRSM NC-side Ash / EAB & HWA Treatments  |  USFS FACTS (FY2020–2026)  |  spraymapca.org",
   usfs_staged=[], local=["nc_ncda_spongy_moth_treatments", "nc_ncda_hwa_chemical_treatments", "nc_nps_grsm_ash_eab_treatments", "nc_nps_grsm_hwa_historic", "nc_nps_grsm_hwa_current"]),
 "TN": dict(fp="47", name="Tennessee", gly="33.25M lbs", ncos="Across 95 counties",
   s2=("STATE / LOCAL PUBLIC RECORDS", "88,815 treatments", ["NPS Great Smoky Mtns HWA treatments (2013–2019): 87,652", "NPS Great Smoky Mtns ash / EAB treatments (2018–2025): 1,163"]),
   s3=("USFS NATIONAL FORESTS (FY2004–2019 & FY2020–2027)", "2,324 chemical treatments", "22.5K acres reported (Cherokee NF & Land Between the Lakes)"),
   legend=[("#58a6ff", "o", "NPS / State / Local Spray Records"), ("#3fb950", "s", "USFS Chemical Treatments (FY2004–2027)"), ("#df571e", "s", "County Glyphosate Intensity (USGS)")],
   src="Sources: USGS PNSP (2013–2019)  |  NPS GRSM HWA (2013–2019) & Ash / EAB Treatments (2018–2025)  |  USFS FACTS (FY2004–2019 & FY2020–2027)  |  spraymapca.org",
   usfs_staged=["tn_usfs_facts_chem_addl"], local=["tn_nps_grsm_hwa_historic", "tn_nps_grsm_ash_eab_treatments"]),
 "ND": dict(fp="38", name="North Dakota", gly="126.86M lbs", ncos="Across 53 counties",
   s2=("LOCAL PUBLIC RECORDS", "59,634 records", ["Cass County mosquito applications in ND: 19,192 (10,131 at section centres)", "Cass ULV adulticide sections (85); Weed Control GPS cells (39,750)", "J & J 2026 log (172, not mapped); Barnes logger (435)"]),
   s3=("USFS NATIONAL FORESTS (FY2020–2027)", "1,131 chemical treatments", "61.6K acres reported"),
   legend=[("#58a6ff", "o", "Local Mosquito & Weed Control Records"), ("#3fb950", "s", "USFS Chemical Treatments (FY2020–27)"), ("#df571e", "s", "County Glyphosate Intensity (USGS)")],
   src="Sources: USGS PNSP (2013–2019)  |  Cass County Vector Control  |  Cass County Weed Control (2020–2026)  |  Barnes County Weed Board (2022–2026)  |  USFS FACTS (FY2020–2027)  |  spraymapca.org",
   usfs_staged=[], local=["nd_barnes_county_weed_board_logger_applications", "nd_cass_county_adulticide_ulv", "nd_cass_county_weed_control_gps_cells", "nd_cass_county_vector_inspections_applications"]),
}
C = CFG[AB]
gly = {r["county_fips"]: float(r["kg"]) * 2.20462 for r in json.load(open(os.path.join(HERE, "glyph_county.json"))) if r["state_fips"] == C["fp"]}
cos_lat = math.cos(math.radians(35.5))
cmap = mcolors.LinearSegmentedColormap.from_list("spraymap_glyph", ["#1a2f4c", "#2d4a6e", "#6d4c2a", "#b45a1e", "#df571e", "#e6432e"])
vals = [v for v in gly.values() if v > 0]
vmin, vmax = math.log10(max(min(vals), 100)), math.log10(max(vals))
patches, colors, xs_all, ys_all = [], [], [], []
for rec, rings in read_polys(os.path.join(HERE, "counties_cb", "cb_2023_us_county_20m")):
    if rec["STATEFP"] != C["fp"]: continue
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
sr = json.load(open(os.path.join(HERE, f"pts_sr_{AB}.json")))
us = json.load(open(os.path.join(HERE, f"pts_usfs_{AB}.json")))
def draw(rs, color, marker, z, size):
    ax.scatter([float(r["lon"]) * cos_lat for r in rs], [float(r["lat"]) for r in rs], s=size, c=color, marker=marker, alpha=0.85, linewidths=0, zorder=z)
if AB == "AR":
    draw([r for r in sr if r["source_key"] in C["usfs_staged"] + C["local"]], "#58a6ff", "o", 3, 9)
else:
    draw([r for r in sr if r["source_key"] in C["local"]], "#58a6ff", "o", 3, 7)
    draw([r for r in sr if r["source_key"] in C["usfs_staged"]], "#3fb950", "s", 4, 10)
draw(us, "#3fb950", "s", 4, 10)
pad_x = (max(xs_all) - min(xs_all)) * 0.03; pad_y = (max(ys_all) - min(ys_all)) * 0.05
ax.set_xlim(min(xs_all) - pad_x, max(xs_all) + pad_x); ax.set_ylim(min(ys_all) - pad_y, max(ys_all) + pad_y)

def fmt(v):
    return f"{v/1e6:.1f}M lbs" if v >= 1e6 else (f"{v/1e3:.1f}K lbs" if v >= 1e3 else f"{v:.0f} lbs")
cax = fig.add_axes([0.048, 0.052, 0.343, 0.018])
cax.imshow([[i / 255.0 for i in range(256)]], aspect="auto", cmap=cmap)
cax.set_xticks([]); cax.set_yticks([])
for sp in cax.spines.values(): sp.set_visible(False)
fig.text(0.048, 0.076, "USGS Agricultural Glyphosate by County (2013-2019 High Est.)", color="#c9d1d9", fontsize=10.5)
lo, hi = 10 ** vmin, 10 ** vmax
for i, xx in enumerate([0.048, 0.14, 0.228, 0.365]):
    v = 10 ** (vmin + (vmax - vmin) * i / 3)
    fig.text(xx, 0.034, fmt(v), color="#8b949e", fontsize=9)
fig.text(0.015, 0.012, C["src"], color="#8b949e", fontsize=8.2)

card = fig.add_axes([0.662, 0.052, 0.314, 0.896], facecolor="none")
card.set_xlim(0, 1); card.set_ylim(0, 1); card.axis("off")
card.add_patch(FancyBboxPatch((0, 0), 1, 1, boxstyle="round,pad=0,rounding_size=0.03", facecolor="#111a2b", edgecolor="#1f2a3d", linewidth=1.2))
card.add_patch(FancyBboxPatch((0.06, 0.915), 0.31, 0.045, boxstyle="round,pad=0,rounding_size=0.012", facecolor="#12351f", edgecolor="#238636", linewidth=1.0))
card.text(0.215, 0.937, "SPRAYMAP", color="#3fb950", fontsize=11.5, fontweight="bold", ha="center", va="center")
card.text(0.94, 0.937, "spraymapca.org", color="#8b949e", fontsize=10.5, ha="right", va="center")
card.text(0.06, 0.855, C["name"], color="#e6edf3", fontsize=26, fontweight="bold", va="center")
card.text(0.06, 0.818, "Public Herbicide & Pesticide Spray Map", color="#9da7b3", fontsize=11.5, va="center")
card.text(0.06, 0.762, "USGS GLYPHOSATE (2013\u20132019 HIGH EST.)", color="#e3b341", fontsize=9.8, fontweight="bold")
card.text(0.06, 0.720, C["gly"], color="#e6edf3", fontsize=21, fontweight="bold")
card.text(0.06, 0.692, C["ncos"], color="#9da7b3", fontsize=10)
card.text(0.06, 0.642, C["s2"][0], color="#58a6ff", fontsize=9.8, fontweight="bold")
card.text(0.06, 0.600, C["s2"][1], color="#e6edf3", fontsize=21, fontweight="bold")
for i, line in enumerate(C["s2"][2]):
    card.text(0.06, 0.570 - i * 0.024, line, color="#9da7b3", fontsize=9.0)
card.text(0.06, 0.480, C["s3"][0], color="#3fb950", fontsize=9.8, fontweight="bold")
card.text(0.06, 0.438, C["s3"][1], color="#e6edf3", fontsize=19, fontweight="bold")
card.text(0.06, 0.410, C["s3"][2], color="#9da7b3", fontsize=10)
card.text(0.06, 0.352, "TOP COUNTIES BY GLYPHOSATE (2013\u20132019)", color="#9da7b3", fontsize=9.5, fontweight="bold")
names = {}
for rec, rings in read_polys(os.path.join(HERE, "counties_cb", "cb_2023_us_county_20m")):
    if rec["STATEFP"] == C["fp"]: names[rec["COUNTYFP"]] = rec["NAME"]
top = sorted(gly.items(), key=lambda kv: -kv[1])[:3]
for i, (cf, v) in enumerate(top):
    yy = 0.322 - i * 0.028
    card.text(0.06, yy, f"{i+1}. {names.get(cf, cf)} County", color="#c9d1d9", fontsize=9.8, va="center")
    card.text(0.94, yy, f"{v/1e6:.2f}M lbs", color="#e3b341", fontsize=9.8, va="center", ha="right", fontweight="bold")
card.plot([0.06, 0.94], [0.225, 0.225], color="#1f2a3d", linewidth=1.0)
card.text(0.06, 0.195, "MAP LAYERS", color="#9da7b3", fontsize=9.5, fontweight="bold")
for i, (c, m, lab) in enumerate(C["legend"]):
    yy = 0.163 - i * 0.030
    card.scatter([0.075], [yy], s=34, c=c, marker=m)
    card.text(0.105, yy, lab, color="#c9d1d9", fontsize=9.8, va="center")
fig.savefig(OUT, dpi=DPI, facecolor=fig.get_facecolor())
im = Image.open(OUT).convert("RGBA")
if im.size != (W, H): im = im.resize((W, H))
im.save(OUT)
print(AB, im.size, im.mode)
