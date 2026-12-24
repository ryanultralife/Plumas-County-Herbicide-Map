import json, csv, collections, hashlib, sys
sys.path.insert(0, '.')
from shp_poly import read_polys
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union
from shapely.prepared import prep

counties = []
for rec, rings in read_polys('counties_cb/cb_2023_us_county_20m'):
    if rec['STATEFP'] == '27':
        g = unary_union([Polygon(r).buffer(0) for r in rings if len(r) >= 4])
        counties.append((rec['NAME'], g, prep(g)))

def county_of(lat, lon):
    if lat is None or lon is None: return None
    p = Point(lon, lat)
    for name, g, pg in counties:
        if pg.contains(p): return name
    best, bd = None, 1e9
    for name, g, pg in counties:
        dd = g.distance(p)
        if dd < bd: bd, best = dd, name
    return best if bd < 0.05 else None

def in_mn(lat, lon):
    return lat is not None and lon is not None and 43.3 <= lat <= 49.5 and -97.4 <= lon <= -89.3

def centroid(geom):
    if not geom or not geom.get('rings'): return None, None
    polys = [Polygon(r).buffer(0) for r in geom['rings'] if len(r) >= 4]
    if not polys: return None, None
    c = unary_union(polys).centroid
    return c.y, c.x

COLS = ['state_abbr','source_key','record_id','year','county','operator','activity','chemical','helicopter','acres','lat','lon','raw_props']
rows_all = json.load(open('facts_MN.json'))
staged = set(int(x) for x in open('mn_staged_ids.txt').read().strip().split(','))
key = 'mn_usfs_facts_chem_addl'
rows = []; excl = collections.Counter(); src = collections.Counter(); agree = collections.Counter()
for r in rows_all:
    a = r['attributes']
    if a['fiscal_year_completed'] is None:
        excl['planned, no completion year'] += 1; continue
    if a['objectid'] in staged:
        excl['already staged in staging.usfs_facts_chem (FY2020-2026 Chemical)'] += 1; continue
    lat, lon = a['latitude'], a['longitude']
    if in_mn(lat, lon):
        src['latitude/longitude fields'] += 1
        if r.get('geometry'):
            cy, cx = centroid(r.get('geometry'))
            agree['both' if cy is not None else 'attrs only'] += 1
            if cy is not None: agree['close' if abs(cy-lat) < 0.02 and abs(cx-lon) < 0.02 else 'far'] += 1
    else:
        cy, cx = centroid(r.get('geometry'))
        if in_mn(cy, cx):
            lat, lon = cy, cx; src['polygon centroid'] += 1
        else:
            lat = lon = None; src['none'] += 1
    cty = a['county_name']
    if cty == 'St Louis': cty = 'St. Louis'
    if not cty and lat is not None: cty = county_of(lat, lon)
    eq = a['equipment']
    heli = 'true' if (eq == 'Aerial sprayer' or a['method'] == 'Aerial Chemical') else ('' if eq in (None, '', 'NA') else 'false')
    acres = a['nbr_units_accomplished'] if a['uom'] == 'ACRES' else None
    rp = {'activity_code': a['activity_code'], 'admin_district': a['admin_district'], 'admin_forest': a['admin_forest'],
          'equipment': eq, 'facts_id': a['facts_id'], 'method': a['method'], 'objectid': a['objectid'],
          'ownership': a['ownership'], 'treatment_name': a['treatment_name'], 'units': a['nbr_units_accomplished'], 'uom': a['uom']}
    rows.append({'state_abbr': 'MN', 'source_key': key, 'record_id': f"{key}_{a['objectid']}", 'year': a['fiscal_year_completed'],
                 'county': cty or '', 'operator': f"USFS \u2014 {a['admin_forest']}", 'activity': a['activity'],
                 'chemical': 'Herbicide / Chemical (USFS FACTS)', 'helicopter': heli,
                 'acres': '' if acres is None else acres,
                 'lat': '' if lat is None else round(lat, 4), 'lon': '' if lon is None else round(lon, 4),
                 'raw_props': json.dumps(rp, sort_keys=True)})
rows.sort(key=lambda r: int(r['record_id'].rsplit('_', 1)[1]))
fn = f'{key}.csv'
with open(fn, 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=COLS); w.writeheader(); w.writerows(rows)
print('rows', len(rows), 'excluded', dict(excl))
print('coord source', dict(src), dict(agree))
print('acres', round(sum(float(r['acres']) for r in rows if r['acres'] != ''), 1))
print('years', dict(sorted(collections.Counter(r['year'] for r in rows).items())))
print('methods', dict(collections.Counter(json.loads(r['raw_props'])['method'] for r in rows)))
print('activities', dict(collections.Counter(r['activity'] for r in rows)))
print('county', collections.Counter(r['county'] for r in rows).most_common())
print('heli', collections.Counter(r['helicopter'] for r in rows))
print('forest', collections.Counter(json.loads(r['raw_props'])['admin_forest'] for r in rows))
print('sha', hashlib.sha256(open(fn, 'rb').read()).hexdigest())
