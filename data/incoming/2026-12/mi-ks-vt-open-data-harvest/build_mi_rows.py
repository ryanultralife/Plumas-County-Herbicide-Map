import os
#!/usr/bin/env python3
"""Build staging rows for (MI / VT). Writes out/<source_key>.json with cleaned rows."""
import json, os, csv, collections, datetime, re, hashlib
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from shapely.prepared import prep
from shp_poly import read_polys

W = os.path.dirname(os.path.abspath(__file__))  # raw ArcGIS pulls (mi/*.json) are regenerated with pull_arcgis_layer.py and are not committed
os.makedirs(f'{W}/out', exist_ok=True)
counties = collections.defaultdict(list)
for rec, rings in read_polys(f'{W}/counties_cb/cb_2023_us_county_20m'):
    if rec['STATEFP'] in ('26', '50'):
        g = unary_union([Polygon(r).buffer(0) for r in rings if len(r) >= 4])
        counties[rec['STATEFP']].append((rec['NAME'], g, prep(g)))

def county_of(stfp, lon, lat):
    if lon is None or lat is None: return None
    p = Point(lon, lat)
    for name, g, pg in counties[stfp]:
        if pg.contains(p): return name
    best, bd = None, 1e9
    for name, g, pg in counties[stfp]:
        d = g.distance(p)
        if d < bd: bd, best = d, name
    return best if bd < 0.05 else None

def rep_point(geom, gt):
    if not geom: return None, None
    try:
        if gt == 'esriGeometryPoint':
            x, y = geom.get('x'), geom.get('y')
            if x is None or y is None: return None, None
            return x, y
        if gt == 'esriGeometryPolyline':
            pts = [p for path in geom['paths'] for p in path]
            if not pts: return None, None
            if len(pts) == 1: return pts[0][0], pts[0][1]
            c = LineString(pts).interpolate(0.5, normalized=True)
            return c.x, c.y
        if gt == 'esriGeometryPolygon':
            ps = [Polygon(r).buffer(0) for r in geom['rings'] if len(r) >= 4]
            if not ps: return None, None
            g = unary_union(ps)
            if g.is_empty: return None, None
            c = g.representative_point()
            return c.x, c.y
    except Exception:
        return None, None
    return None, None

def utc(v):
    return datetime.datetime.fromtimestamp(v / 1000, datetime.UTC) if isinstance(v, (int, float)) else None

def acres_of_sqft(v):
    return round(v / 43560.0, 4) if isinstance(v, (int, float)) and v > 0 else None

report = {}

# ---------------- Michigan: Oakland County CISMA completed ROW treatments ----------------
M = f'{W}/mi'
rows = []
excl = collections.Counter()
def add_oak_row(layer, fname, contractor, date_kind):
    L = json.load(open(f'{M}/{fname}.json'))
    gt = L['geometryType']
    seen = set()
    for f in L['features']:
        a = f['attributes']
        act = None
        if layer in (1, 3, 4, 8):
            act = (a.get('TaskAction') or '').strip()
            low = act.lower()
            if low.startswith('no ') or low == '':
                blank = '(blank)'
                excl[f'L{layer} action={(act or blank)!r}'] += 1
                continue
            if layer == 8:
                d = utc(a.get('Task_Date'))
                yr = a.get('TreatYR')
                year = yr if yr else (d.year if d else None)
                date = d.date().isoformat() if d else None
                if d and d.year == 1899: date = None
            else:
                d = utc(a.get('Task_Date'))
                if d and d.year == 1899: d = None
                date = d.date().isoformat() if d else None
                year = d.year if d else (a.get('TreatYR') if a.get('TreatYR') and a.get('TreatYR') < 2100 else None)
            target = (a.get('Tar_Spe_1') or '').strip() or None
        else:
            act = 'Completed ROW treatment (method not in public view)'
            if layer == 6:
                d = utc(a.get('TaskDate'))
            else:
                s = a.get('StartTime')
                d = None
                if s:
                    for fmt in ('%m/%d/%Y %I:%M:%S %p', '%m/%d/%y %I:%M%p'):
                        try:
                            d = datetime.datetime.strptime(s.strip(), fmt); break
                        except ValueError:
                            pass
                    if d is None: raise ValueError('unparsed date ' + s)
            date = d.date().isoformat() if d else None
            year = d.year if d else None
            target = (a.get('Target1') or a.get('TargetSpec') or a.get('Weed1') or '').strip().lstrip("'").strip() or None
        gk = (json.dumps(f.get('geometry'), sort_keys=True), date)
        if gk in seen:
            excl[f'L{layer} exact duplicate (same geometry and date)'] += 1
            continue
        seen.add(gk)
        lon, lat = rep_point(f.get('geometry'), gt)
        rows.append(dict(state_abbr='MI', source_key='mi_oakland_cisma_row_invasive_treatments',
            record_id=f'oak_row_l{layer}_{a["OBJECTID"]}', year=year, county=county_of('26', lon, lat),
            operator='Oakland County CISMA / Road Commission for Oakland County (RCOC) right-of-way program',
            activity=f'Roadside invasive plant treatment ({act.strip()})',
            chemical='Herbicide (product not in public view)' if layer in (2, 5, 6) else 'Herbicide (product not in public view)',
            helicopter=False, acres=None, lat=round(lat, 6) if lat is not None else None, lon=round(lon, 6) if lon is not None else None,
            raw_props={k: v for k, v in dict(layer=layer, contractor=contractor, treatment_date=date, target_species=target,
                        treat_year_field=a.get('TreatYR'), geom_type=gt.replace('esriGeometry', '').lower()).items() if v is not None}))
for layer, fn, con in [(8, 'oak_row_l8', 'various (2020-2022)'), (4, 'oak_row_l4', 'Stantec / GEI (FY23)'), (6, 'oak_row_l6', 'PLM (FY23)'),
                       (3, 'oak_row_l3', 'Stantec (FY24)'), (5, 'oak_row_l5', 'PLM (FY24)'), (1, 'oak_row_l1', 'Stantec (FY25)'), (2, 'oak_row_l2', 'PLM (FY25)')]:
    add_oak_row(layer, fn, con, None)
excl['L7 ROW_FY23NoTreatment (no-treatment layer)'] = len(json.load(open(f'{M}/oak_row_l7.json'))['features'])
report['mi_oakland_cisma_row_invasive_treatments'] = dict(rows=len(rows), excluded=dict(excl))
json.dump(rows, open(f'{W}/out/mi_oakland_cisma_row_invasive_treatments.json', 'w'))

# ---------------- Michigan: Oakland County Parks / CISMA chemical control ----------------
L = json.load(open(f'{M}/oak_parks_chem.json'))
rows = []; excl = collections.Counter(); seen = set()
for f in L['features']:
    a = f['attributes']
    act = (a.get('TaskAction') or '').strip()
    if act.lower() in ('girdle', 'no action'):
        excl[f'action={act}'] += 1; continue
    d = utc(a.get('TaskDate'))
    date = d.date().isoformat() if d else None
    tgt = (a.get('TargetSp1') or '').strip() or None
    sig = (json.dumps(f.get('geometry'), sort_keys=True), date, act.lower(), tgt)
    if sig in seen:
        excl['exact duplicate (same geometry, date, action, target)'] += 1; continue
    seen.add(sig)
    lon, lat = rep_point(f.get('geometry'), L['geometryType'])
    if lon is None: excl['no geometry (kept, unmapped)'] += 1
    park = (a.get('ParkName') or '').strip() or None
    ac = a.get('Acreage')
    rows.append(dict(state_abbr='MI', source_key='mi_oakland_parks_cisma_chemical_control',
        record_id=f'oak_chem_{a["OBJECTID"]}', year=d.year if d else None, county=county_of('26', lon, lat),
        operator='Oakland County Parks and Recreation / Oakland County CISMA',
        activity='Invasive plant chemical control' + (f' ({act})' if act else ' (method not recorded)'),
        chemical='Herbicide (product not in public view)', helicopter=False,
        acres=round(ac, 4) if isinstance(ac, (int, float)) and ac > 0 else None,
        lat=round(lat, 6) if lat is not None else None, lon=round(lon, 6) if lon is not None else None,
        raw_props={k: v for k, v in dict(park=park, treatment_date=date, target_species=tgt).items() if v is not None}))
report['mi_oakland_parks_cisma_chemical_control'] = dict(rows=len(rows), excluded=dict(excl))
json.dump(rows, open(f'{W}/out/mi_oakland_parks_cisma_chemical_control.json', 'w'))

# ---------------- Michigan: CAKE CISMA treatments ----------------
rows = []
L = json.load(open(f'{M}/cake_crh.json'))
for f in L['features']:
    a = f['attributes']; d = utc(a.get('date_time'))
    lon, lat = rep_point(f.get('geometry'), L['geometryType'])
    chem = (a.get('Text_Single_line_2') or '').strip().rstrip('(').strip() or None
    rows.append(dict(state_abbr='MI', source_key='mi_cake_cisma_invasive_treatments', record_id=f'cake_crh_{a["OBJECTID"]}',
        year=d.year if d else None, county=county_of('26', lon, lat), operator='CAKE CISMA (Charlevoix, Antrim, Kalkaska, Emmet Cooperative Invasive Species Management Area)',
        activity='Invasive plant herbicide treatment', chemical=chem, helicopter=False, acres=acres_of_sqft(a.get('Area_treated_sq_ft')),
        lat=round(lat, 6) if lat is not None else None, lon=round(lon, 6) if lon is not None else None,
        raw_props=dict(layer='Dec_2026_CRH_Cosner_Bennett_Treatments', treatment_date=d.date().isoformat() if d else None,
                       target_species=a.get('Text_Single_line'), area_treated_sq_ft=a.get('Area_treated_sq_ft'))))
L = json.load(open(f'{M}/cake_grna.json'))
for f in L['features']:
    a = f['attributes']; d = utc(a.get('Date_and_time'))
    lon, lat = rep_point(f.get('geometry'), L['geometryType'])
    rows.append(dict(state_abbr='MI', source_key='mi_cake_cisma_invasive_treatments', record_id=f'cake_grna_{a["OBJECTID"]}',
        year=d.year if d else None, county=county_of('26', lon, lat), operator='CAKE CISMA (Charlevoix, Antrim, Kalkaska, Emmet Cooperative Invasive Species Management Area)',
        activity='Invasive plant herbicide treatment (cut stump)', chemical=(a.get('Chemical_used') or '').strip() or None, helicopter=False, acres=None,
        lat=round(lat, 6) if lat is not None else None, lon=round(lon, 6) if lon is not None else None,
        raw_props=dict(layer='GRNA_Cut_Stump_12.26', treatment_date=d.date().isoformat() if d else None, target_species=a.get('Species_Treated'))))
report['mi_cake_cisma_invasive_treatments'] = dict(rows=len(rows))
json.dump(rows, open(f'{W}/out/mi_cake_cisma_invasive_treatments.json', 'w'))

# ---------------- Michigan: DNR state forest pesticide treatments ----------------
L = json.load(open(f'{M}/dnr_completed.json'))
rows = []; excl = collections.Counter(); seen = set()
for f in L['features']:
    a = f['attributes']
    if a.get('TreatmentType') != 6: continue
    if a.get('ApprovalStatus') != 11:
        excl['not completed'] += 1; continue
    ps = utc(a.get('ProposedStartDate')); sc = utc(a.get('ApprovalStatusChangeDate'))
    year = ps.year if ps and ps.year >= 2000 else (sc.year if sc else None)
    basis = 'ProposedStartDate' if ps and ps.year >= 2000 else 'ApprovalStatusChangeDate'
    sig = (json.dumps(f.get('geometry'), sort_keys=True), year)
    if sig in seen:
        excl['exact duplicate (same geometry and year)'] += 1; continue
    seen.add(sig)
    lon, lat = rep_point(f.get('geometry'), L['geometryType'])
    ac = a.get('Acres')
    rows.append(dict(state_abbr='MI', source_key='mi_dnr_state_forest_pesticide_treatments', record_id=f'midnr_pesticide_{a["OBJECTID"]}',
        year=year, county=county_of('26', lon, lat), operator='Michigan Department of Natural Resources (state forest)',
        activity='State forest pesticide treatment (completed)', chemical='Herbicide / pesticide (product not recorded)', helicopter=False,
        acres=round(ac, 2) if isinstance(ac, (int, float)) and ac > 0 else None,
        lat=round(lat, 6) if lat is not None else None, lon=round(lon, 6) if lon is not None else None,
        raw_props=dict(treatment_name=a.get('TreatmentName'), treatment_method_code=a.get('TreatmentMethod'), year_basis=basis,
                       proposed_start=ps.date().isoformat() if ps and ps.year >= 2000 else None,
                       status_change=sc.date().isoformat() if sc else None, stand_id=a.get('StandID'))))
report['mi_dnr_state_forest_pesticide_treatments'] = dict(rows=len(rows), excluded=dict(excl))
json.dump(rows, open(f'{W}/out/mi_dnr_state_forest_pesticide_treatments.json', 'w'))
print(json.dumps(report, indent=1))
json.dump(report, open(f'{W}/out/mi_build_report.json', 'w'), indent=1)
