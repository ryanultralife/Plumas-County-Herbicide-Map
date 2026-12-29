"""Build the staged NY FACTS and Franklin County, IA spray-point rows from the raw pulls.

Raw pulls are not committed. Set RAW_DIR to the folder holding the raw JSON.
The no-spray reference polygons are written only if PRIVATE_REF_DIR is set, and never into the repo.
"""
import json, csv, hashlib, collections, datetime as dt
from pathlib import Path
HERE = Path(__file__).resolve().parent
L = Path(__import__('os').environ.get('RAW_DIR', HERE / 'raw'))
OUT = HERE
PRIV = Path(__import__('os').environ['PRIVATE_REF_DIR']) if __import__('os').environ.get('PRIVATE_REF_DIR') else None
cols = ['state_abbr','source_key','record_id','year','county','operator','activity','chemical','helicopter','acres','lat','lon','raw_props']

def utcdate(ms):
    return dt.datetime.fromtimestamp(ms/1000, dt.timezone.utc).date().isoformat() if ms is not None else None

def props(d):
    return json.dumps(d, sort_keys=True, ensure_ascii=False)

# ---------- New York FACTS ----------
NY_KEY = 'ny_usfs_facts_chem_completed_pre2020'
d = json.load(open(L/'facts_ny_geom_true.json'))
sel = [f for f in d['features'] if f['attributes']['fiscal_year_completed'] and f['attributes']['fiscal_year_completed'] < 2020]
assert len(sel) == 117
ny = []
for f in sorted(sel, key=lambda f: f['attributes']['objectid']):
    a = f['attributes']
    lat, lon = a['latitude'], a['longitude']
    note = None
    if lat is None or lon is None:
        lat = lon = None
        note = 'no coordinates in source'
    elif not (40.4 <= lat <= 45.1 and -79.8 <= lon <= -71.8) or (lat == 45.0 and lon == -77.0):
        note = 'source coordinate %s, %s is a placeholder outside the treatment area; not used' % (lat, lon)
        lat = lon = None
    rp = {
        'objectid': a['objectid'],
        'facts_id': a['facts_id'],
        'suid': a['suid'],
        'method': a['method'],
        'equipment': a['equipment'],
        'activity_code': a['activity_code'],
        'admin_forest': a['admin_forest'],
        'admin_district': a['admin_district'],
        'ownership': a['ownership'],
        'date_completed': utcdate(a['date_completed']),
        'units': a['nbr_units_accomplished'],
        'uom': a['uom'],
        'reported_acres_accomplished': a['nbr_units_accomplished'],
        'site_nbr_of_units': a['site_nbr_of_units'],
        'gis_acres': a['gis_acres'],
        'acres_basis': 'FACTS acres accomplished, reported value; not included in treated-acre totals',
        'has_polygon': bool(f.get('geometry')),
    }
    if note:
        rp['coordinate_note'] = note
    eq = a['equipment'] or ''
    ny.append({
        'state_abbr': 'NY', 'source_key': NY_KEY,
        'record_id': f'{NY_KEY}_{a["objectid"]}',
        'year': a['fiscal_year_completed'],
        'county': a['county_name'] or '',
        'operator': 'USFS — 20',
        'activity': a['activity'],
        'chemical': 'Herbicide / Chemical (USFS FACTS)',
        'helicopter': 'false',
        'acres': '',
        'lat': '' if lat is None else lat,
        'lon': '' if lon is None else lon,
        'raw_props': props(rp),
    })

# ---------- Iowa Franklin County ----------
IA_KEY = 'ia_franklin_county_vegetation_management_spray_points'
def load(name):
    return json.load(open(L/name))['features']
f20 = load('Vegetation_Points_2020.json')
f21 = load('Vegetation_Points_2021.json')
assert len(f20) == 484 and len(f21) == 295

excluded = []
cand = []
for f in f20:
    a = f['attributes']
    if a['done'] == 'No':
        excluded.append(('2020', a['FID'], 'done = No'))
        continue
    cand.append(('2020', f))
for f in f21:
    a = f['attributes']
    if a['work_type'] == 'Bare_Ground':
        reason = 'Bare_Ground, Chem_yes_n = no' if a['Chem_yes_n'] == 'no' else 'Bare_Ground, chemical flag blank'
        if a['date_start'] is None:
            reason += '; undated'
        excluded.append(('2021', a['FID'], reason))
        continue
    assert a['work_type'] == 'Sprayed_Spot'
    cand.append(('2021', f))

# same-coordinate pairs among candidates (and note pairs involving excluded rows)
groups = collections.defaultdict(list)
for yr, f in cand:
    g = f['geometry']
    groups[(round(g['x'], 7), round(g['y'], 7))].append((yr, f))

cmp_fields_skip = {'FID','globalid','GlobalID_2','worker_nam','Creator','Editor','CreationDa','CreationDate','EditDate'}
dropped = []
kept_pairs = []
for k, lst in groups.items():
    if len(lst) < 2:
        continue
    lst = sorted(lst, key=lambda t: t[1]['attributes']['FID'])
    base = lst[0]
    for other in lst[1:]:
        a, b = base[1]['attributes'], other[1]['attributes']
        keys = [x for x in a if x not in cmp_fields_skip]
        if all(a.get(x) == b.get(x) for x in keys) and base[0] == other[0]:
            dropped.append((other[0], b['FID'], a['FID']))
        else:
            diff = [x for x in keys if a.get(x) != b.get(x)]
            kept_pairs.append((base[0], a['FID'], other[0], b['FID'], diff))

drop_ids = {(yr, fid) for yr, fid, _ in dropped}
ia = []
for yr, f in cand:
    a = f['attributes']
    if (yr, a['FID']) in drop_ids:
        continue
    g = f['geometry']
    date = utcdate(a['date_start'])
    rp = {
        'layer': f'Vegetation_Points_{yr}',
        'fid': a['FID'],
        'globalid': a['globalid'].strip('{}'),
        'date': date,
        'date_basis': 'date_start calendar date in UTC; source values are midnight UTC',
        'work_type': a['work_type'],
        'road': a['road_prima'].strip() or None,
        'department': a['department'].strip() or None,
    }
    if yr == '2020':
        rp['done'] = a['done'].strip() or None
        rp['target_plants'] = None if a['plant_spec'] in (None, 'None', '') else a['plant_spec']
    else:
        rp['side_of_road'] = a['side_of_ro'].strip() or None
        rp['chem_yes_n'] = a['Chem_yes_n'].strip() or None
    year = int(date[:4]) if date else int(yr)
    ia.append({
        'state_abbr': 'IA', 'source_key': IA_KEY,
        'record_id': f"{IA_KEY}_{yr}_{a['globalid'].strip('{}')}",
        'year': year,
        'county': 'Franklin',
        'operator': 'Franklin County, IA Vegetation Management Program',
        'activity': 'Roadside vegetation chemical spray (' + a['work_type'].replace('_', ' ').lower() + ')',
        'chemical': 'Chemical spray (product not recorded)',
        'helicopter': 'false',
        'acres': '',
        'lat': round(g['y'], 7),
        'lon': round(g['x'], 7),
        'raw_props': props(rp),
    })

def write(path, rows):
    with open(path, 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=cols, lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    return hashlib.sha256(path.read_bytes()).hexdigest()

h_ny = write(OUT/'ny-usfs-facts-chemical-completed-pre2020.csv', ny)
h_ia = write(OUT/'ia-franklin-county-vegetation-management-spray-points.csv', ia)

# excluded list without personal fields
with open(OUT/'ia-franklin-county-excluded.csv', 'w', newline='') as fh:
    w = csv.writer(fh, lineterminator='\n')
    w.writerow(['layer_year','fid','reason'])
    for yr, fid, reason in excluded:
        w.writerow([yr, fid, reason])
    for yr, fid, kept in dropped:
        w.writerow([yr, fid, f'true duplicate of FID {kept} (same coordinates, date and attributes)'])

# private no-spray reference, outside the repo
poly = json.load(open(L/'AGOL_Vegetation_Management_Program_Polygons_Public_View.json'))
if PRIV is not None:
    PRIV.mkdir(parents=True, exist_ok=True)
    (PRIV/'franklin_county_ia_no_spray_reference.json').write_text(json.dumps(poly))

summary = {
    'ny_rows': len(ny),
    'ny_sha256': h_ny,
    'ny_reported_acres_accomplished': round(sum(json.loads(r['raw_props'])['reported_acres_accomplished'] for r in ny), 1),
    'ny_geolocated': sum(1 for r in ny if r['lat'] != ''),
    'ny_coordinate_notes': [r['record_id'] for r in ny if 'coordinate_note' in json.loads(r['raw_props'])],
    'ia_rows': len(ia),
    'ia_sha256': h_ia,
    'ia_by_layer': dict(collections.Counter(json.loads(r['raw_props'])['layer'] for r in ia)),
    'ia_excluded': collections.Counter(reason for _, _, reason in excluded),
    'ia_dropped_duplicates': dropped,
    'ia_kept_pairs': kept_pairs,
    'ia_done_blank_kept': sum(1 for r in ia if json.loads(r['raw_props'])['layer'].endswith('2020') and json.loads(r['raw_props'])['done'] is None),
    'ia_done_yes_kept': sum(1 for r in ia if json.loads(r['raw_props']).get('done') == 'Yes'),
    'ia_years': dict(collections.Counter(r['year'] for r in ia)),
    'ia_dates': (min(json.loads(r['raw_props'])['date'] for r in ia if json.loads(r['raw_props'])['date']), max(json.loads(r['raw_props'])['date'] for r in ia if json.loads(r['raw_props'])['date'])),
    'nospray_polygons': len(poly['features']),
    'nospray_work_type': dict(collections.Counter(f['attributes']['WORK_TYPE'] for f in poly['features'])),
}
print(json.dumps(summary, indent=1, default=str))
