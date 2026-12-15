#!/usr/bin/env python3
"""Nevada County Public Works (roadside weed abatement): weekly herbicide work log, 2025-2026.

Input: one workbook, sheet 'Weekly Data' (one row per work day: date, roads, weather, public
interactions, crew size, hours, brand names). It has no operator, permit, quantity, pounds or
coordinates, so nothing here can become a pounds record; it is an application-day / road-name
reference.

Outputs (data/incoming/2026-12/nevada-pw/):
  nevada-pw-weekly-2025-2026.csv   one row per work day (as delivered, cleaned)
  nevada-pw-weekly-roads.csv       one row per work day x road name, for later road matching
  normalize_summary.json

Cleaning, never inventing:
  * road lists are split on ';', upper-cased, whitespace collapsed (McCOURTNEY ROAD = MCCOURTNEY ROAD);
  * the export cuts names at 20 characters. A cut name ending ' ROA' is completed to ' ROAD'; a 20-character
    name that does not end in a complete street-type word is kept as delivered and flagged name_truncated=1
    (never guessed);
  * 'Hours Worked' arrives as a clock-time cell (e.g. 05:17); it is read as hours:minutes of work and
    written as decimal hours (hours_worked_decimal). That reading is an assumption (confidence medium);
  * free-text and every kept cell are scrubbed for emails, phones and street addresses.
No names, permit numbers or contact details are in the source sheet.

Usage (from the repo root):
    python data/incoming/2026-12/normalize_nevada_pw.py <raw folder>
"""
import os, sys, csv, json, re, collections
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from calagpermits_common import read_sheet, scrub, clean

SRC = 'Nevada_County_Weekly_DATA.xlsx'
OUT = os.path.join(HERE, 'nevada-pw')


def hours(v):
    m = re.match(r'^(\d+):(\d{2})(?::(\d{2}))?$', v or '')
    if not m:
        return ''
    return f"{int(m.group(1)) + int(m.group(2)) / 60 + int(m.group(3) or 0) / 3600:.2f}"


COMPLETE = {'ROAD', 'RD', 'DR', 'DRIVE', 'LANE', 'LN', 'COURT', 'CT', 'WAY', 'CROSSING', 'STREET', 'ST',
            'AVENUE', 'AVE', 'GRADE', 'HWY', 'HIGHWAY', 'CIRCLE', 'PLACE', 'TRAIL', 'BRIDGE'}


def road(name):
    n = ' '.join(name.upper().split())
    if n.endswith(' ROA'):
        return n + 'D', 0, 'ROA completed to ROAD'
    # exactly 20 characters and not ending in a complete street-type word: probably cut by the export
    trunc = len(name.strip()) == 20 and n.split()[-1].strip('.') not in COMPLETE
    return n, int(trunc), ''


def main(raw):
    os.makedirs(OUT, exist_ok=True)
    hdr, rows = read_sheet(os.path.join(raw, SRC), 'Weekly Data')
    I = {h: i for i, h in enumerate(hdr)}
    hits = collections.Counter()
    days, roads = [], []
    for r in rows:
        d = r[I['Application Date']][:10]
        prods = [p.strip().upper() for p in r[I['Brand Name of Herbicides']].split(';') if p.strip()]
        rl = []
        for raw_name in r[I['Location of Service']].split(';'):
            if raw_name.strip():
                rl.append(road(raw_name))
        days.append(dict(
            application_date=d,
            roads='|'.join(x[0] for x in rl), n_roads=len(rl),
            products='|'.join(prods),
            weather=scrub(r[I['Weather Conditions']], hits, 'weather'),
            public_interactions=scrub(r[I['Public Interactions']], hits, 'public_interactions'),
            work_description=r[I['Work Description']], services_performed=r[I['Services Performed']],
            workers=r[I['Number of Workers']], hours_worked_decimal=hours(r[I['Hours Worked']])))
        for k, (nm, tr, note) in enumerate(rl, 1):
            roads.append(dict(application_date=d, road_seq=k, road_name=nm, name_truncated=tr,
                              name_note=note, products='|'.join(prods)))
    cols = list(days[0])
    with open(os.path.join(OUT, 'nevada-pw-weekly-2025-2026.csv'), 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, cols, lineterminator='\n'); w.writeheader(); w.writerows(days)
    with open(os.path.join(OUT, 'nevada-pw-weekly-roads.csv'), 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, list(roads[0]), lineterminator='\n'); w.writeheader(); w.writerows(roads)
    yrs = collections.Counter(x['application_date'][:4] for x in days)
    prod = collections.Counter(p for x in days for p in x['products'].split('|') if p)
    s = dict(source_sheet='Weekly Data', rows_in=len(rows), work_days=len(days),
             road_rows=len(roads), distinct_road_names=len({x['road_name'] for x in roads}),
             probably_truncated_kept_as_delivered=sum(1 for x in roads if x['name_truncated']),
             truncated_names_completed=sum(1 for x in roads if x['name_note']),
             first_date=min(x['application_date'] for x in days), last_date=max(x['application_date'] for x in days),
             by_year=dict(sorted(yrs.items())), product_day_counts=dict(prod.most_common()),
             scrubbed_cells=dict(hits))
    json.dump(s, open(os.path.join(OUT, 'normalize_summary.json'), 'w'), indent=1)
    print(json.dumps(s, indent=1))


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(f"usage: python {os.path.basename(sys.argv[0])} <raw folder>")
    main(sys.argv[1])
