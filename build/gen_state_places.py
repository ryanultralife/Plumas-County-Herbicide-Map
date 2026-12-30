#!/usr/bin/env python3
"""County outlines and town points for the state pages.

    python3 build/gen_state_places.py COUNTIES_10M_JSON CITIES_JSON

COUNTIES_10M_JSON is counties-10m.json from us-atlas 3.0.1 (U.S. Census Bureau boundaries, public
domain). CITIES_JSON is cities.json from the cities.json 1.1.67 data file (GeoNames, CC BY 4.0).
Both are data files only; no code from them is used on the site.
Writes data/us/counties/<st>.json and data/us/towns/<st>.json.
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
FIPS = dict(zip('01 02 04 05 06 08 09 10 12 13 15 16 17 18 19 20 21 22 23 24 25 26 27 28 29 30 31 32 33 34 35 36 37 38 39 40 41 42 44 45 46 47 48 49 50 51 53 54 55 56'.split(),
                'AL AK AZ AR CA CO CT DE FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY'.split()))


def decode(topo):
    (sx, sy), (tx, ty) = topo['transform']['scale'], topo['transform']['translate']
    arcs = []
    for arc in topo['arcs']:
        x = y = 0
        pts = []
        for dx, dy in arc:
            x += dx
            y += dy
            pts.append((round(x * sx + tx, 3), round(y * sy + ty, 3)))
        arcs.append(pts)
    return arcs


def ring(arcs, ids):
    out = []
    for i in ids:
        pts = arcs[i] if i >= 0 else arcs[~i][::-1]
        out.extend(pts if not out else pts[1:])
    flat = [out[0]]
    for p in out[1:]:
        if p != flat[-1]:
            flat.append(p)
    return [list(p) for p in flat]


def polys(arcs, geom):
    if geom['type'] == 'Polygon':
        return [[ring(arcs, r) for r in geom['arcs']]]
    return [[ring(arcs, r) for r in poly] for poly in geom['arcs']]


def main():
    topo = json.load(open(sys.argv[1], encoding='utf-8'))
    arcs = decode(topo)
    states = {FIPS[g['id']]: {'outline': polys(arcs, g), 'counties': []} for g in topo['objects']['states']['geometries'] if g['id'] in FIPS}
    for g in topo['objects']['counties']['geometries']:
        st = FIPS.get(g['id'][:2])
        if st and g.get('arcs'):
            states[st]['counties'].append({'f': g['id'], 'n': g['properties']['name'], 'p': [p for p in polys(arcs, g) if len(p[0]) > 3]})
    towns = {}
    for c in json.load(open(sys.argv[2], encoding='utf-8')):
        if c['country'] == 'US' and c['admin1'] in states and not re.search(r'\b(Addition|Census|County)\b', c['name']):
            towns.setdefault(c['admin1'], set()).add((c['name'], round(float(c['lat']), 3), round(float(c['lng']), 3)))
    for st, d in states.items():
        if st == 'CA':
            continue
        d['counties'].sort(key=lambda c: c['n'])
        # Same county name twice (Baltimore city and county, St. Louis city and county, Virginia's cities): say which is the city.
        seen = {}
        for c in d['counties']:
            seen.setdefault(c['n'], []).append(c)
        for same in seen.values():
            if len(same) > 1:
                for c in same:
                    if int(c['f'][2:]) >= 510:
                        c['n'] += ' (city)'
        d['outline'] = [p for p in d['outline'] if len(p[0]) > 3]
        d['source'] = 'U.S. Census Bureau county boundaries, from us-atlas 3.0.1'
        (ROOT / 'data/us/counties' / (st.lower() + '.json')).write_text(json.dumps(d, separators=(',', ':')), encoding='utf-8')
        (ROOT / 'data/us/towns' / (st.lower() + '.json')).write_text(json.dumps(
            {'source': 'GeoNames (geonames.org), CC BY 4.0', 'towns': sorted(towns.get(st, []))}, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')


if __name__ == '__main__':
    main()
