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
MN = unary_union([g for _, g, _ in counties])
def county_of(lat, lon):
    p = Point(lon, lat)
    for name, g, pg in counties:
        if pg.contains(p): return name
    best, bd = None, 1e9
    for name, g, pg in counties:
        dd = g.distance(p)
        if dd < bd: bd, best = dd, name
    return best if bd < 0.05 else None

AG = {'FWS': 'U.S. Fish & Wildlife Service', 'BIA': 'Bureau of Indian Affairs'}
COLS = ['state_abbr','source_key','record_id','year','county','operator','activity','chemical','helicopter','acres','lat','lon','raw_props']
key = 'mn_doi_fuels_chemical'
rows = []
for f in json.load(open('nifc_mn.json'))['features']:
    a = f['attributes']; g = f['geometry']
    assert a['State'] == 'MN' and a['TreatmentStatus'] == 'Completed'
    assert a['TreatmentCategory'] == 'Chemical' or a['TreatmentType'] in ('Chemical', 'Herbicide')
    u = unary_union([Polygon(r).buffer(0) for r in g['rings'] if len(r) >= 4])
    c = u.centroid
    # multipart polygon whose centroid falls outside Minnesota: use a point guaranteed inside the polygon
    if not MN.contains(c): c = u.representative_point()
    lat, lon = round(c.y, 6), round(c.x, 6)
    rp = {'agency': a['Agency'], 'category': a['TreatmentCategory'], 'objectid': a['OBJECTID'], 'status': a['TreatmentStatus'],
          'treatment_name': a['TreatmentName'], 'type': a['TreatmentType'], 'unit': a['UnitName']}
    rows.append({'state_abbr': 'MN', 'source_key': key, 'record_id': f"mn_doi_ift_{a['OBJECTID']}", 'year': a['ActualCompletionFY'],
                 'county': county_of(lat, lon) or '', 'operator': f"{AG[a['Agency']]} ({a['UnitName']})",
                 'activity': f"Federal fuels treatment ({a['TreatmentType']})", 'chemical': a['TreatmentType'], 'helicopter': '',
                 'acres': a['TreatmentAcres'], 'lat': lat, 'lon': lon, 'raw_props': json.dumps(rp, sort_keys=True)})
rows.sort(key=lambda r: r['record_id'])
fn = key + '.csv'
with open(fn, 'w', newline='') as fh:
    w = csv.DictWriter(fh, fieldnames=COLS); w.writeheader(); w.writerows(rows)
print(len(rows), 'acres', sum(r['acres'] for r in rows), collections.Counter(r['year'] for r in rows), collections.Counter(r['county'] for r in rows))
print(hashlib.sha256(open(fn, 'rb').read()).hexdigest())
