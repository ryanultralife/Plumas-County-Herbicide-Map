import json, csv, collections, hashlib
from shp_poly import read_polys
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union
from shapely.prepared import prep

counties = []
for rec, rings in read_polys('counties_cb/cb_2023_us_county_20m'):
    if rec['STATEFP'] in ('47', '01', '05'):
        g = unary_union([Polygon(r).buffer(0) for r in rings if len(r) >= 4])
        counties.append((rec['STATEFP'], rec['NAME'], g, prep(g)))
STF = {'TN': '47', 'AL': '01', 'AR': '05'}
def county_of(st, lat, lon):
    if lat is None or lon is None: return None
    p = Point(lon, lat)
    for fp, name, g, pg in counties:
        if fp == STF[st] and pg.contains(p): return name
    best, bd = None, 1e9
    for fp, name, g, pg in counties:
        if fp == STF[st]:
            dd = g.distance(p)
            if dd < bd: bd, best = dd, name
    return best if bd < 0.05 else None

def valid(st, lat, lon):
    if lat is None or lon is None: return False
    return {'TN': (34.9, 36.7, -90.4, -81.6), 'AL': (30.1, 35.1, -88.6, -84.8), 'AR': (32.9, 36.6, -94.7, -89.6)}[st][0] <= lat <= {'TN': (34.9, 36.7, -90.4, -81.6), 'AL': (30.1, 35.1, -88.6, -84.8), 'AR': (32.9, 36.6, -94.7, -89.6)}[st][1] and {'TN': (34.9, 36.7, -90.4, -81.6), 'AL': (30.1, 35.1, -88.6, -84.8), 'AR': (32.9, 36.6, -94.7, -89.6)}[st][2] <= lon <= {'TN': (34.9, 36.7, -90.4, -81.6), 'AL': (30.1, 35.1, -88.6, -84.8), 'AR': (32.9, 36.6, -94.7, -89.6)}[st][3]

COLS = ['state_abbr','source_key','record_id','year','county','operator','activity','chemical','helicopter','acres','lat','lon','raw_props']
facts = json.load(open('facts_tn_al_ar_ok.json'))
nat = set(int(x) for x in open('staged_usfs_ids.txt').read().split(','))
EXCL_ACT = ('Survey', 'Monitoring', 'Certification')
stats = {}
for st in ('TN', 'AL', 'AR'):
    key = f'{st.lower()}_usfs_facts_chem_addl'
    rows = []
    excl = collections.Counter()
    for x in facts:
        if x['state_abbr'] != st or x['fiscal_year_completed'] is None: continue
        if x['objectid'] in nat: continue
        if st == 'AR' and x['method'] == 'Chemical' and 2010 <= x['fiscal_year_completed'] < 2020:
            excl['already staged ar_usfs_facts_chem_fy2010_2019'] += 1; continue
        if any(w in (x['activity'] or '') for w in EXCL_ACT):
            excl['survey/monitoring/certification activity: ' + x['activity']] += 1; continue
        lat, lon = x['latitude'], x['longitude']
        if not valid(st, lat, lon): lat = lon = None
        county = x['county_name'] or (county_of(st, lat, lon) if lat is not None else None)
        acres = x['nbr_units_accomplished'] if x['uom'] == 'ACRES' else None
        rp = {'activity_code': x['activity_code'], 'admin_district': x['admin_district'], 'admin_forest': x['admin_forest'],
              'equipment': x['equipment'], 'facts_id': x['facts_id'], 'method': x['method'], 'objectid': x['objectid'],
              'ownership': x['ownership'], 'treatment_name': x['treatment_name'], 'units': x['nbr_units_accomplished'], 'uom': x['uom']}
        rows.append({'state_abbr': st, 'source_key': key, 'record_id': f"{key}_{x['objectid']}", 'year': x['fiscal_year_completed'],
                     'county': county or '', 'operator': f"USFS — {x['admin_forest']}", 'activity': x['activity'],
                     'chemical': 'Herbicide / Chemical (USFS FACTS)', 'helicopter': 'false',
                     'acres': '' if acres is None else acres,
                     'lat': '' if lat is None else round(lat, 4), 'lon': '' if lon is None else round(lon, 4),
                     'raw_props': json.dumps(rp, sort_keys=True)})
    rows.sort(key=lambda r: int(r['record_id'].rsplit('_', 1)[1]))
    fn = f'out/{key}.csv'
    with open(fn, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=COLS); w.writeheader(); w.writerows(rows)
    stats[key] = {'rows': len(rows), 'excluded': dict(excl),
                  'by_method_period': dict(collections.Counter(f"{json.loads(r['raw_props'])['method']} {'pre2020' if r['year'] < 2020 else '2020+'}" for r in rows)),
                  'years': [min(r['year'] for r in rows), max(r['year'] for r in rows)],
                  'geolocated': sum(1 for r in rows if r['lat'] != ''),
                  'acres': round(sum(float(r['acres']) for r in rows if r['acres'] != ''), 1),
                  'by_forest': dict(collections.Counter(json.loads(r['raw_props'])['admin_forest'] for r in rows)),
                  'activities': dict(collections.Counter(r['activity'] for r in rows).most_common()),
                  'no_county': sum(1 for r in rows if not r['county']),
                  'sha256': hashlib.sha256(open(fn, 'rb').read()).hexdigest()}

# GRSM ash
ash = json.load(open('ash_all.json'))
key = 'tn_nps_grsm_ash_eab_treatments'
rows = []
for f in ash:
    a = f['attributes']
    if a['_st'] != 'TN' or a.get('DATAACCESS') != 'Unrestricted': continue
    lat, lon = round(a['_lat'], 6), round(a['_lon'], 6)
    cty = a.get('COUNTY') if a.get('COUNTY') not in (None, '', 'No County Found') else county_of('TN', lat, lon)
    rp = {'park': 'Great Smoky Mountains National Park', 'data_access': a.get('DATAACCESS'), 'loc_id': a.get('LOC_ID'), 'loc_name': a.get('LOC_NAME')}
    rows.append({'state_abbr': 'TN', 'source_key': key, 'record_id': str(a['OBJECTID']), 'year': a['YEAR_TREATED'], 'county': cty or '',
                 'operator': 'National Park Service (GRSM)', 'activity': 'Emerald ash borer ash tree treatment',
                 'chemical': 'Insecticide / chemical treatment (EAB ash treatment; product not listed in source)', 'helicopter': 'false',
                 'acres': '', 'lat': lat, 'lon': lon, 'raw_props': json.dumps(rp, sort_keys=True)})
rows.sort(key=lambda r: int(r['record_id']))
fn = f'out/{key}.csv'
with open(fn, 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=COLS); w.writeheader(); w.writerows(rows)
stats[key] = {'rows': len(rows), 'years': dict(sorted(collections.Counter(r['year'] for r in rows).items())),
              'counties': dict(collections.Counter(r['county'] for r in rows)), 'sha256': hashlib.sha256(open(fn, 'rb').read()).hexdigest()}

# Angeles NF (CA) - CSV only, not loaded
ang = json.load(open('facts_angeles.json'))
pub = {int(t.split(':')[0]) for t in open('public_la_facts_ids.txt').read().split(',')}
rows = []
for x in ang:
    if x['objectid'] in pub or x['fiscal_year_completed'] is None: continue
    lat, lon = x['latitude'], x['longitude']
    if lat is None or not (33 < lat < 35.5 and -119.5 < lon < -117): lat = lon = None
    rows.append({'state_abbr': 'CA', 'source_key': 'ca_usfs_angeles_nf_manual_chemical_not_loaded', 'record_id': f"facts:{x['objectid']}",
                 'year': x['fiscal_year_completed'], 'county': x['county_name'] or '', 'operator': 'USFS — 01', 'activity': x['activity'],
                 'chemical': 'Herbicide / Chemical (USFS FACTS)', 'helicopter': 'false', 'acres': x['nbr_units_accomplished'] if x['uom'] == 'ACRES' else '',
                 'lat': '' if lat is None else round(lat, 4), 'lon': '' if lon is None else round(lon, 4),
                 'raw_props': json.dumps({'activity_code': x['activity_code'], 'admin_district': x['admin_district'], 'admin_forest': x['admin_forest'],
                    'equipment': x['equipment'], 'facts_id': x['facts_id'], 'method': x['method'], 'objectid': x['objectid'], 'ownership': x['ownership'],
                    'treatment_name': x['treatment_name'], 'units': x['nbr_units_accomplished'], 'uom': x['uom']}, sort_keys=True)})
rows.sort(key=lambda r: int(r['record_id'].split(':')[1]))
fn = 'out/angeles.csv'
with open(fn, 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=COLS); w.writeheader(); w.writerows(rows)
stats['angeles'] = {'rows': len(rows), 'years': dict(sorted(collections.Counter(r['year'] for r in rows).items())),
                    'geolocated': sum(1 for r in rows if r['lat'] != ''), 'acres': round(sum(float(r['acres']) for r in rows if r['acres'] != ''), 1),
                    'activities': dict(collections.Counter(r['activity'] for r in rows)), 'sha256': hashlib.sha256(open(fn, 'rb').read()).hexdigest()}
json.dump(stats, open('out/stats.json', 'w'), indent=1)
print(json.dumps(stats, indent=1))
