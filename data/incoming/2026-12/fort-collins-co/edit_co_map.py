#!/usr/bin/env python3
"""Update the text on the existing Colorado state map (states/maps/co.png).

The Fort Collins rows have no coordinates, so no points are added; only the
"State / local public records" count, its source line and the footer change.
Usage: python3 edit_co_map.py <existing co.png> <output co.png>
"""
import sys
from PIL import Image, ImageDraw, ImageFont

src, out = sys.argv[1], sys.argv[2]
im = Image.open(src).convert('RGBA')
d = ImageDraw.Draw(im)
CARD = (17, 26, 39, 255)
BG = (11, 17, 26, 255)
fb = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 22)
fs = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 13)
ff = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 12)
d.rectangle([1050, 372, 1230, 397], fill=CARD)
d.text((1052, 371), '1,946 records', fill=(248, 250, 252, 255), font=fb)
d.rectangle([1050, 404, 1480, 420], fill=CARD)
d.text((1050, 405), 'S. Suburban Parks; Elbert County ROW; Fort Collins records (none mapped)', fill=(148, 163, 184, 255), font=fs)
d.rectangle([36, 914, 1130, 930], fill=BG)
d.text((38, 916), 'Sources: USGS PNSP (2013-2019)  \u2022  USFS FACTS (FY2020-2027)  \u2022  BLM VTRT  \u2022  CO South Suburban Parks (2024-2026)  \u2022  Elbert County 2025  \u2022  City of Fort Collins 2020-2026  |  spraymapca.org', fill=(100, 116, 139, 255), font=ff)
im.save(out, 'PNG')
print(im.size, im.mode)
