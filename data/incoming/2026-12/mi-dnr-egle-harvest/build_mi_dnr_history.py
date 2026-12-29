#!/usr/bin/env python3
"""Build staging rows for Michigan DNR Mi State Forest Treatment History, pesticide treatments
not already staged from the Public Forest Inventory Completed Treatments layer (source 150).

Input: Mi_State_Forest_1_pest_geom.json (layer query TreatmentType=6, outSR=4326), regenerated with:
  .../Mi_State_Forest/FeatureServer/1/query?where=TreatmentType%3D6&outFields=*&returnGeometry=true&outSR=4326
Raw pulls are not committed.
"""
import json, csv, collections, datetime, hashlib, os, re, sys
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union
from shapely.prepared import prep
from shp_poly import read_polys

W = os.path.dirname(os.path.abspath(__file__))
STAGED_CSV = sys.argv[1]  # committed source-150 CSV
SOURCE_KEY = 'mi_dnr_state_forest_pesticide_treatment_history'

counties = []
for rec, rings in read_polys(f'{W}/counties_cb/cb_2023_us_county_20m'):
    if rec['STATEFP'] == '26':
        g = unary_union([Polygon(r).buffer(0) for r in rings if len(r) >= 4])
        counties.append((rec['NAME'], g, prep(g)))

def county_of(lon, lat):
    if lon is None or lat is None: return None
    p = Point(lon, lat)
    for name, g, pg in counties:
        if pg.contains(p): return name
    best, bd = None, 1e9
    for name, g, pg in counties:
        d = g.distance(p)
        if d < bd: bd, best = d, name
    return best if bd < 0.05 else None

def rep_point(geom):
    ps = [Polygon(r).buffer(0) for r in geom['rings'] if len(r) >= 4]
    u = unary_union(ps)
    if u.is_empty: return None, None
    c = u.representative_point()
    return c.x, c.y

def utc(v):
    return datetime.datetime.fromtimestamp(v / 1000, datetime.UTC) if isinstance(v, (int, float)) else None

staged = list(csv.DictReader(open(STAGED_CSV)))
staged_names = set(json.loads(r['raw_props'])['treatment_name'] for r in staged)
feats = json.load(open(f'{W}/Mi_State_Forest_1_pest_geom.json'))
rows, held, excl = [], [], collections.Counter()
seen = set()
for f in feats:
    a = f['attributes']
    if a.get('TreatmentType') != 6: continue
    if a.get('ApprovalStatus') != 11:
        excl['not completed'] += 1; continue
    if a['TreatmentName'] in staged_names:
        excl['treatment name already staged in source 150'] += 1; continue
    ps = utc(a.get('ProposedStartDate'))
    if ps is None or ps.year < 2000 or ps.year > 2026:
        held.append(dict(treatment_name=a['TreatmentName'], proposed_start=ps.date().isoformat() if ps else None,
                         approval_date=(utc(a.get('ApprovalDate')).date().isoformat() if utc(a.get('ApprovalDate')) else None),
                         acres=a.get('Acres'), reason='completed status but proposed start is a placeholder or later than 2026; no usable treatment year'))
        continue
    sig = (json.dumps(f.get('geometry'), sort_keys=True), ps.year)
    if sig in seen:
        excl['exact duplicate (same geometry and year)'] += 1; continue
    seen.add(sig)
    lon, lat = rep_point(f['geometry'])
    ac = a.get('Acres')
    rows.append(dict(state_abbr='MI', source_key=SOURCE_KEY, record_id=f'midnr_hist_pesticide_{a["OBJECTID"]}',
        year=ps.year, county=county_of(lon, lat), operator='Michigan Department of Natural Resources (state forest)',
        activity='State forest pesticide treatment (completed)', chemical='Herbicide / pesticide (product not recorded)', helicopter=False,
        acres=round(ac, 2) if isinstance(ac, (int, float)) and ac > 0 else None,
        lat=round(lat, 6) if lat is not None else None, lon=round(lon, 6) if lon is not None else None,
        raw_props=dict(treatment_name=a.get('TreatmentName'), treatment_method_code=a.get('TreatmentMethod'),
                       year_basis='ProposedStartDate', proposed_start=ps.date().isoformat(),
                       approval_date=(utc(a.get('ApprovalDate')).date().isoformat() if utc(a.get('ApprovalDate')) and utc(a.get('ApprovalDate')).year >= 2000 else None),
                       forest_key=a.get('ForestKey'), layer='Mi State Forest - Treatment History')))
rows.sort(key=lambda r: r['record_id'])
cols = ['state_abbr','source_key','record_id','year','county','operator','activity','chemical','helicopter','acres','lat','lon','raw_props']
out = f'{W}/{SOURCE_KEY}.csv'
with open(out, 'w', newline='') as fh:
    w = csv.writer(fh, lineterminator='\n')
    w.writerow(cols)
    for r in rows:
        w.writerow([r[c] if c != 'raw_props' else json.dumps(r[c]) for c in cols])
json.dump(rows, open(f'{W}/{SOURCE_KEY}.json', 'w'))
def base(n):
    m = re.match(r'^(.*?)(-Spray|\.\d+_Spray|_Spray)(x*)$', n, re.I)
    return ((m.group(1) + m.group(2)).lower() if m else n.lower())
apps = set((base(r['raw_props']['treatment_name']), r['year']) for r in rows)
rep = dict(history_pesticide_features=len(feats), staged_rows=len(rows), distinct_applications=len(apps),
           excluded=dict(excl), held_not_staged=held,
           years=dict(sorted(collections.Counter(r['year'] for r in rows).items())),
           acres=round(sum(r['acres'] or 0 for r in rows), 1),
           unmapped=sum(1 for r in rows if r['lat'] is None), no_county=sum(1 for r in rows if not r['county']),
           counties=dict(collections.Counter(r['county'] for r in rows).most_common()),
           sha256=hashlib.sha256(open(out, 'rb').read()).hexdigest())
json.dump(rep, open(f'{W}/build_report.json', 'w'), indent=1)
print(json.dumps(rep, indent=1))
