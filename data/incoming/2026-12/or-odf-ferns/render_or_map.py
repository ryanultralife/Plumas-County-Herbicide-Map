#!/usr/bin/env python3
"""Render states/maps/or.png (1540x946 RGBA) for the Oregon state page."""
import json, math, struct, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MplPolygon, FancyBboxPatch
from matplotlib.collections import PatchCollection
import matplotlib.colors as mcolors
from PIL import Image

SHP = sys.argv[1]
PTS = json.load(open(sys.argv[2]))
GLYPH = json.load(open(sys.argv[3]))
OTHER = json.load(open(sys.argv[4]))
OUT = sys.argv[5]

def read_counties(base, statefp):
    dbf = open(base + ".dbf", "rb").read()
    num_rec, hdr_len, rec_len = struct.unpack("<IHH", dbf[4:12])
    fields, pos = [], 32
    while dbf[pos] != 0x0D:
        fields.append((dbf[pos:pos+11].split(b"\x00", 1)[0].decode("ascii"), dbf[pos+16]))
        pos += 32
    records, off = [], hdr_len
    for _ in range(num_rec):
        rec, p = {}, off + 1
        for name, flen in fields:
            rec[name] = dbf[p:p+flen].decode("latin1").strip(); p += flen
        records.append(rec); off += rec_len
    shp = open(base + ".shp", "rb").read()
    p, out, idx = 100, [], 0
    while p < len(shp) and idx < len(records):
        _, content_len = struct.unpack(">II", shp[p:p+8]); p += 8
        end_p = p + content_len * 2
        rec = records[idx]; idx += 1
        if rec.get("STATEFP") == statefp and struct.unpack("<I", shp[p:p+4])[0] == 5:
            n_parts, n_pts = struct.unpack("<II", shp[p+36:p+44])
            parts = list(struct.unpack(f"<{n_parts}I", shp[p+44:p+44+4*n_parts])) + [n_pts]
            po = p + 44 + 4 * n_parts
            pts = [struct.unpack("<dd", shp[po+16*i:po+16*(i+1)]) for i in range(n_pts)]
            out.append((rec.get("COUNTYFP", ""), [pts[parts[i]:parts[i+1]] for i in range(n_parts)]))
        p = end_p
    return out

cos_lat = math.cos(math.radians(44.0))
cmap = mcolors.LinearSegmentedColormap.from_list("spraymap_glyph", ["#1a2f4c", "#2d4a6e", "#6d4c2a", "#b45a1e", "#df571e", "#e6432e"])
lbs = {k: v * 2.20462 for k, v in GLYPH.items()}
vals = [v for v in lbs.values() if v > 0]
vmin, vmax = math.log10(max(min(vals), 100)), math.log10(max(vals))
patches, colors, xs_all, ys_all = [], [], [], []
for cf, rings in read_counties(SHP, "41"):
    v = lbs.get(cf, 0)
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

def xy(rows):
    return [float(r["lon"]) * cos_lat for r in rows], [float(r["lat"]) for r in rows]

blm = [r for r in OTHER if r["src"] == "blm"]
usfs = [r for r in OTHER if r["src"] == "usfs"]
f_old = [r for r in PTS if r["source_key"] == "or_ferns_2020_2026"]
f_pre = [r for r in PTS if r["source_key"] == "or_ferns_pre2020"]
f_heli = [r for r in f_old + f_pre if r["heli"] > 0 and r["heli"] == r["n"]]
f_old_g = [r for r in f_old if not (r["heli"] > 0 and r["heli"] == r["n"])]
f_pre_g = [r for r in f_pre if not (r["heli"] > 0 and r["heli"] == r["n"])]

x, y = xy(blm); ax.scatter(x, y, s=9, c="#a371f7", marker="s", alpha=0.75, linewidths=0, zorder=2)
x, y = xy(usfs); ax.scatter(x, y, s=10, c="#3fb950", marker="s", alpha=0.8, linewidths=0, zorder=3)
x, y = xy(f_pre_g); ax.scatter(x, y, s=12, facecolors="none", edgecolors="#79e0e6", marker="o", linewidths=0.7, alpha=0.9, zorder=4)
x, y = xy(f_old_g); ax.scatter(x, y, s=9, c="#58a6ff", marker="o", alpha=0.9, linewidths=0, zorder=5)
x, y = xy(f_heli); ax.scatter(x, y, s=9, c="#ff6b81", marker="o", alpha=0.9, linewidths=0, zorder=6)

pad_x = (max(xs_all) - min(xs_all)) * 0.03
pad_y = (max(ys_all) - min(ys_all)) * 0.05
ax.set_xlim(min(xs_all) - pad_x, max(xs_all) + pad_x)
ax.set_ylim(min(ys_all) - pad_y, max(ys_all) + pad_y)

cax = fig.add_axes([0.048, 0.052, 0.343, 0.018])
cax.imshow([[i / 255.0 for i in range(256)]], aspect="auto", cmap=cmap)
cax.set_xticks([]); cax.set_yticks([])
for sp in cax.spines.values(): sp.set_visible(False)
fig.text(0.048, 0.076, "USGS Agricultural Glyphosate by County (2013-2019 High Est.)", color="#c9d1d9", fontsize=10.5)
for xx, lab in [(0.048, "3,101 lbs"), (0.14, "26.6K lbs"), (0.228, "228.0K lbs"), (0.391, "1.95M lbs")]:
    fig.text(xx, 0.034, lab, color="#8b949e", fontsize=9)
fig.text(0.015, 0.012, "Sources: USGS PNSP (2013-2019)  |  USFS FACTS (FY2020-2027)  |  BLM VTRT  |  ODF FERNS Forestry Notifications of planned operations (2014-2026)  |  spraymapca.org", color="#8b949e", fontsize=8.2)

card_ax = fig.add_axes([0.662, 0.052, 0.314, 0.896], facecolor="none")
card_ax.set_xlim(0, 1); card_ax.set_ylim(0, 1); card_ax.axis("off")
card_ax.add_patch(FancyBboxPatch((0, 0), 1, 1, boxstyle="round,pad=0,rounding_size=0.03", facecolor="#111a2b", edgecolor="#1f2a3d", linewidth=1.2))
card_ax.add_patch(FancyBboxPatch((0.06, 0.915), 0.31, 0.045, boxstyle="round,pad=0,rounding_size=0.012", facecolor="#12351f", edgecolor="#238636", linewidth=1.0))
card_ax.text(0.215, 0.937, "SPRAYMAP", color="#3fb950", fontsize=11.5, fontweight="bold", ha="center", va="center")
card_ax.text(0.94, 0.937, "spraymapca.org", color="#8b949e", fontsize=10.5, ha="right", va="center")
card_ax.text(0.06, 0.855, "Oregon", color="#e6edf3", fontsize=26, fontweight="bold", va="center")
card_ax.text(0.06, 0.818, "Public Herbicide & Pesticide Spray Map", color="#9da7b3", fontsize=11.5, va="center")

card_ax.text(0.06, 0.762, "USGS GLYPHOSATE (2013-2019 HIGH EST.)", color="#e3b341", fontsize=9.8, fontweight="bold")
card_ax.text(0.06, 0.720, "9.34M lbs", color="#e6edf3", fontsize=21, fontweight="bold")
card_ax.text(0.06, 0.692, "Across 36 counties", color="#9da7b3", fontsize=10)

card_ax.text(0.06, 0.642, "ODF FERNS FORESTRY NOTIFICATIONS (2014-2026)", color="#58a6ff", fontsize=9.8, fontweight="bold")
card_ax.text(0.06, 0.600, "77,423 notifications", color="#e6edf3", fontsize=21, fontweight="bold")
card_ax.text(0.06, 0.570, "Planned operations, not confirmed applications", color="#f0b4be", fontsize=9.8)
card_ax.text(0.06, 0.546, "2020-2026: 49,934 on map (11,593 helicopter)", color="#9da7b3", fontsize=9.6)
card_ax.text(0.06, 0.523, "2014-2019: 27,489; 4,184 helicopter status unknown", color="#9da7b3", fontsize=9.6)

card_ax.text(0.06, 0.470, "USFS NATIONAL FORESTS (FY2020-2027)", color="#3fb950", fontsize=9.8, fontweight="bold")
card_ax.text(0.06, 0.428, "14,389 chemical treatments", color="#e6edf3", fontsize=19, fontweight="bold")
card_ax.text(0.06, 0.400, "169.0K acres reported", color="#9da7b3", fontsize=10)

card_ax.text(0.06, 0.348, "BLM CHEMICAL TREATMENTS", color="#a371f7", fontsize=9.8, fontweight="bold")
card_ax.text(0.06, 0.306, "42,931 treatment polygons", color="#e6edf3", fontsize=19, fontweight="bold")
card_ax.text(0.06, 0.278, "8.37M acres reported", color="#9da7b3", fontsize=10)

card_ax.plot([0.06, 0.94], [0.245, 0.245], color="#1f2a3d", linewidth=1.0)
card_ax.text(0.06, 0.215, "MAP LAYERS", color="#9da7b3", fontsize=9.5, fontweight="bold")
items = [
    ("#ff6b81", "o", "FERNS helicopter notifications"),
    ("#58a6ff", "o", "FERNS notifications 2020-2026"),
    ("#79e0e6", "o", "FERNS notifications 2014-2019 (planned)"),
    ("#3fb950", "s", "USFS chemical treatments (FY20-27)"),
    ("#a371f7", "s", "BLM chemical treatments"),
    ("#df571e", "s", "County glyphosate intensity (USGS)"),
]
for i, (c, m, lab) in enumerate(items):
    yy = 0.183 - i * 0.028
    if lab.startswith("FERNS notifications 2014"):
        card_ax.scatter([0.075], [yy], s=34, facecolors="none", edgecolors=c, marker=m, linewidths=1.2)
    else:
        card_ax.scatter([0.075], [yy], s=34, c=c, marker=m)
    card_ax.text(0.105, yy, lab, color="#c9d1d9", fontsize=9.8, va="center")

fig.savefig(OUT, dpi=DPI, facecolor=fig.get_facecolor())
im = Image.open(OUT).convert("RGBA")
if im.size != (W, H):
    im = im.resize((W, H))
im.save(OUT)
print(im.size, im.mode)
