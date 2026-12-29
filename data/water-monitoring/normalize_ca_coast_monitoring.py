#!/usr/bin/env python3
"""Normalize the Bay Area and Southern California water pesticide monitoring sets.

Monitoring results, not applications. This script does not touch any database.
It writes a privacy-scrubbed gzip CSV in the staging.water_monitoring_results
layout, which build_public_extract.py reads to regenerate the map layer.

    python3 data/water-monitoring/normalize_ca_coast_monitoring.py --work <dir> --download
    python3 data/water-monitoring/normalize_ca_coast_monitoring.py --work <dir>

--work is a scratch directory outside the repository. Needs duckdb (with its
spatial extension) and python-calamine.
"""

import argparse
import collections
import csv
import gzip
import hashlib
import io
import json
import math
import re
import sys
import time
import zipfile
from pathlib import Path

import duckdb

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import normalize_followup_monitoring as nf  # noqa: E402
import build_public_extract as bpe  # noqa: E402
import build_pws_lookup as bpl  # noqa: E402

COLUMNS = nf.COLUMNS
CFG = json.loads((HERE / 'ca_coast_sources.json').read_text(encoding='utf-8'))
OUT_PATH = HERE / 'ca_coast_monitoring_results.csv.gz'
STATS_PATH = HERE / 'ca_coast_monitoring_stats.json'

REGIONS_URL = ('https://gispublic.waterboards.ca.gov/portalserver/rest/services/Hosted/'
               'Regional_Board_Boundary_Features/FeatureServer/1/query?where=1%3D1&outFields=rb,rb_name&outSR=4326&f=geojson')
SURF_BASE = 'https://www.cdpr.ca.gov/wp-content/uploads/2026/06/'
SDWIS_BASE = 'https://www.waterboards.ca.gov/drinking_water/certlic/drinkingwater/documents/edtlibrary/'
SURF_FILES = {'sw': 'surf_water_data_2018-2025', 'ss': 'surf_sediment_data_all', 'so': 'surf_water_data_1950-2009'}
COUNTIES = {'ALAMEDA', 'CONTRA COSTA', 'MARIN', 'NAPA', 'SAN FRANCISCO', 'SAN MATEO', 'SANTA CLARA', 'SOLANO', 'SONOMA',
            'LOS ANGELES', 'ORANGE', 'VENTURA', 'SAN DIEGO', 'RIVERSIDE', 'SAN BERNARDINO'}

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('--work', required=True, help='scratch directory for raw downloads, outside the repository')
ap.add_argument('--download', action='store_true', help='download any missing raw files first')
ap.add_argument('--out', default=str(OUT_PATH))
ap.add_argument('--stats', default=str(STATS_PATH))
ARGS = ap.parse_args()
W = Path(ARGS.work)
if ARGS.download:
    W.mkdir(parents=True, exist_ok=True)
    nf.fetch(nf.CEDEN_URL, W / 'ceden.parquet')
    nf.fetch(REGIONS_URL, W / 'rb_boundaries.geojson')
    for name in SURF_FILES.values():
        nf.fetch(SURF_BASE + name + '.xlsx', W / (name + '.xlsx'))
    for z in ('SDWIS4', 'SDWIS5'):
        nf.fetch(SDWIS_BASE + z + '.zip', W / (z + '.zip'))


def prepare():
    from python_calamine import CalamineWorkbook
    con = duckdb.connect(str(W / 'ca_coast.duckdb'))
    con.execute('install spatial; load spatial')
    have = {t[0] for t in con.execute('show tables').fetchall()}
    if 'dw2' in have:
        return con
    src = str(W / 'ceden.parquet').replace("'", "''")
    con.execute('create or replace table reg(rb int, g geometry)')
    for f in json.loads((W / 'rb_boundaries.geojson').read_text(encoding='utf-8'))['features']:
        if f['properties']['rb'] in AREA:
            con.execute('insert into reg values (?, ST_GeomFromGeoJSON(?))', [f['properties']['rb'], json.dumps(f['geometry'])])
    con.execute(f"create or replace table pts as select distinct Latitude lat, Longitude lon from read_parquet('{src}') "
                'where Latitude between 32 and 39 and Longitude between -123.5 and -116')
    con.execute('create or replace table rp as select lat, lon, min(rb) rb from pts, reg where ST_Contains(g, ST_Point(lon,lat)) group by all')
    con.execute('create or replace table pl(a varchar)')
    con.executemany('insert into pl values (?)', [(x,) for x in sorted(set(nf.CFG['ceden_pesticides'] + CFG['ceden_extra_pesticides']))])
    con.execute(f"create or replace table ced as select rp.rb, t.* from read_parquet('{src}') t join rp on t.Latitude=rp.lat "
                'and t.Longitude=rp.lon where trim(DW_AnalyteName) in (select a from pl)')
    con.execute(f"create or replace table cpre as select cast(left(StationCode,1) as int) rb, t.* from read_parquet('{src}') t "
                "where trim(DW_AnalyteName) in (select a from pl) and regexp_matches(StationCode,'^(20[1-7]|40[1-9]|41[0-2]|80[1-9]|90[1-9]|91[01])[A-Za-z_-]') "
                'and Latitude>0 and (Latitude, Longitude) not in (select (lat,lon) from rp)')
    for tbl, name in SURF_FILES.items():
        rows = CalamineWorkbook.from_path(str(W / (name + '.xlsx'))).get_sheet_by_index(0).to_python()
        hi = next(i for i, r in enumerate(rows[:20]) if sum(1 for v in r if v not in ('', None)) > 5)
        hdr = [str(h).strip() for h in rows[hi]]
        p = W / (tbl + '.csv')
        with open(p, 'w', newline='', encoding='utf-8') as fh:
            w = csv.writer(fh)
            w.writerow(hdr + ['_line'])
            for i, r in enumerate(rows[hi + 1:], start=hi + 2):
                w.writerow([(str(int(v)) if isinstance(v, float) and v.is_integer() else v) for v in r] + [i])
        del rows
        con.execute(f"create or replace table {tbl} as select * from read_csv('{p}', all_varchar=true, header=true)")
        p.unlink()
    con.execute('create or replace table spts as select distinct try_cast(Latitude as double) lat, try_cast(Longitude as double) lon '
                'from (select Latitude,Longitude from sw union all select Latitude,Longitude from ss)')
    con.execute('create or replace table srp as select lat, lon, min(rb) rb from spts, reg where ST_Contains(g, ST_Point(lon,lat)) group by all')
    for tbl in ('sw', 'ss'):
        con.execute(f'create or replace table {tbl}r as select srp.rb, x.* from {tbl} x join srp on '
                    'try_cast(x.Latitude as double)=srp.lat and try_cast(x.Longitude as double)=srp.lon')
    p = W / 'sdwis_area.tsv'
    dmap = CFG['sdwis_pesticides']
    with open(p, 'w', encoding='utf-8') as out:
        for z in ('SDWIS4', 'SDWIS5'):
            with zipfile.ZipFile(W / (z + '.zip')) as zf, zf.open(z + '.tab') as fh:
                t = io.TextIOWrapper(fh, encoding='utf-8', errors='replace', newline='')
                h = t.readline().rstrip('\r\n').split('\t')
                if z == 'SDWIS4':
                    out.write('\t'.join(h + ['_src', '_line']) + '\n')
                ix = {k: i for i, k in enumerate(h)}
                for n, line in enumerate(t, start=2):
                    f = line.rstrip('\r\n').split('\t')
                    if len(f) != len(h) or f[ix['Principal County Served']].strip() not in COUNTIES:
                        continue
                    if f[ix['Analyte Name']].strip() in dmap:
                        out.write('\t'.join(x.strip() for x in f) + f'\t{z}\t{n}\n')
    con.execute(f"create or replace table sdwis as select * from read_csv('{p}', delim='\t', quote='', escape='', all_varchar=true, header=true)")
    p.unlink()
    con.execute('create or replace table dp(a varchar, b varchar)')
    con.executemany('insert into dp values (?,?)', list(dmap.items()))
    con.execute("""create or replace table dw as select s.*, dp.b an, strptime("Sample Date",'%m-%d-%Y')::date d from sdwis s join dp on s."Analyte Name"=dp.a""")
    con.execute("""create or replace table dw2 as select * from dw where "System Status"='A' and "Federal Water System Classification" in ('C','NTNC','NC') and "Facility Status"='A'""")
    return con


SURFACE_FROM = '2020-01-01'
DRINK_FROM = '2025-01-01'
AREA = {2: 'r2', 4: 'r4', 8: 'r8', 9: 'r9'}

SURF_NON_PESTICIDE = {
    '1,2-dichloropropane', '1,4-dichlorobenzene (p-dcb0', '2,4,5-trichlorophenol', '2,4,6-trichlorophenol',
    '2,4-dinitrophenol', '5-chloro-2-(2,4-dichlorophenoxy) phenol', 'acrylonitrile', 'biphenyl', 'bromide',
    'carbon disulfide', 'carbon tetrachloride', 'copper', 'dissolved copper', 'dimethyl phthalate',
    'ethyl alcohol', 'ethylene dichloride', 'methylene chloride', 'naphthalene', 'ortho-dichlorobenzene',
    'p-nitrophenol', 'phenol', 'tetrachloroethylene', 'trichlorofluoromethane', 'xylene', 'na'}

CEDEN_AGENCY = {
    'Calleguas Creek TMDL Work Plan Monitoring': 'Calleguas Creek watershed monitoring',
    'Riverside County NPDES MS4 Monitoring Program': 'Riverside County stormwater monitoring',
    'National Pollutant Discharge Elimination System': 'San Diego Region stormwater permit monitoring',
    'Total Maximum Daily Load': 'San Diego Region pollution-limit monitoring',
    'SW Mon Coalition Regional Watershed Monitoring': 'Southern California Stormwater Monitoring Coalition',
    'Proposition 50': 'Proposition 50 monitoring',
    'BASMAA Regional Monitoring Coalition': 'Bay Area Stormwater Management Agencies Association',
    'Machado Lake Eutrophic, Algae, Ammonia, and Odors (Nutrient) TMDL Compliance Monitoring': 'Machado Lake monitoring',
}

SURF_NAMES = {
    '19_54': 'Dominguez Channel at Artesia and Vermont',
    '19_246': 'San Gabriel River',
    '19_379': 'Coyote Creek before merging with San Gabriel River',
    '19_441': 'Outlet to Festividad Street',
    '30_200': 'Bolsa Chica Channel',
    '30_201': 'Anaheim-Barber City Channel',
    '30_24': 'Storm drain to Salt Creek, north neighborhood (SC3)',
    '30_25': 'Storm drain to Salt Creek, south neighborhood (SC1)',
    '30_26': 'Salt Creek below Niguel Road bridge (SC5)',
    '30_29': 'Storm drain to Wood Canyon and Aliso Creek, south neighborhood (WC3)',
    '30_30': 'Storm drain above constructed wetland to Wood Canyon and Aliso Creek (WC1)',
    '30_42': 'Storm drain in Laguna Niguel, north side canyon (SC4)',
    '30_44': 'Storm drain in Laguna Niguel at the Salt Creek outlet (SC7)',
    '30_46': 'Storm drain in Laguna Niguel, east neighborhood (SC2)',
    '37_388': 'Monitoring site SDR4',
    '37_56': 'San Diego River at Fashion Valley Road (SDR101)',
    '33_2': 'Santa Ana River below Prado Dam',
    '07_143': 'Ettie Street Pump Station',
    '19_446': 'Southern Los Angeles River storm drain north of Whittier Blvd',
    '19_447': 'Northern Los Angeles River storm drain north of Whittier Blvd',
}
CEDEN_NAMES = {
    'CSD_RSW-001_MMA': 'Receiving water site RSW-001',
    'CSD_RSW-003_MMC': 'Receiving water site RSW-003',
    '201WLK160': 'Walker Creek',
    '205GUATRM': 'Guadalupe River at Trimble Road',
    'SANLORCRKUP': 'San Lorenzo Creek Upper',
    '07_HITCH': 'Arroyo Simi East of Hitch Boulevard',
    '10_GATE': 'Conejo Creek Hill Canyon Below N Fork',
    '13_BELT': 'Conejo Creek S Fork Behind Belt Press Building',
    'FC-13': 'Forester Creek at Washington (FC-13)',
    'SM_OUT026': 'San Marcos OUT026 Carlsbad',
    'SM_OUT10236-1': 'San Marcos OUT10236-1 Carlsbad',
    'Tor-S3': 'Machado Lake study site Tor-S3',
}
DRINK_EXTRA_HERB = {'Diquat', 'Endothall', 'DCPA', 'DCPA mono/di-acid degradates'}
DRINK_FUMIGANTS = {'DBCP', 'Ethylene dibromide'}

rows = []
stats = collections.defaultdict(collections.Counter)

def num(x):
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v if math.isfinite(v) else None

def fmt(x):
    v = num(x)
    if v is None:
        return None
    if isinstance(x, str):
        s = x.strip()
        if '.' in s and 'e' not in s.lower():
            s = s.rstrip('0').rstrip('.')
        return s or '0'
    return repr(v) if not v.is_integer() else str(int(v))

def lim(x):
    v = num(x)
    return fmt(x) if v is not None and v > 0 else None

def add(ds, source, ident, qa, hold=None, **kw):
    r = {c: None for c in COLUMNS}
    r.update(kw)
    r['dataset'] = ds
    r['state'] = 'CA'
    r['record_class'] = 'environmental'
    r['analyte_group'] = r['analyte_group'] or nf.group(r['analyte'])
    if r['detect_status'] == 'non_detect':
        r['numeric_value'] = None
    if not hold and r['detect_status'] in ('detect', 'estimated_detect') and not r['unit']:
        hold = 'no_unit'
    if hold:
        qa.append('hold=' + hold)
        stats[ds]['held_' + hold] += 1
    r['qa_note'] = '; '.join(x for x in qa if x)
    r['_source'], r['_ident'] = source, ident
    rows.append(r)

def fetch(con, sql):
    cur = con.execute(sql)
    cols = [d[0] for d in cur.description]
    return [dict(zip(cols, t)) for t in cur.fetchall()]

con = prepare()

# ---------- already loaded ----------
ALIAS = {'cispermethrin': 'permethrincis', 'transpermethrin': 'permethrintrans'}
def akey(a):
    k = nf.norm_analyte(a or '')
    return ALIAS.get(k, k)

loaded = collections.defaultdict(list)
prior = []
for load in nf.loader.LOADERS:
    prior.extend(load())
prior.extend(bpe.load_followup_rows())
prior = [r for r in prior if r.get('state') == 'CA']
for r in prior:
    r = {k: ('' if v is None else str(v)) for k, v in r.items()}
    lat, lon = num(r['latitude']), num(r['longitude'])
    if lat is None or lon is None or not re.match(r'\d{4}-\d\d-\d\d', r['sample_date'] or ''):
        continue
    loaded[r['sample_date'][:10]].append((lat, lon, akey(r['analyte']), (r['station_id'] or '').replace('CEDEN-', ''), r['dataset'], (r['media'] or '').lower()))

def near(a, b, c, d, tol=0.003):
    return abs(a - c) < tol and abs(b - d) < tol

def loaded_hit(date, lat, lon, analyte, sid, media):
    k = akey(analyte)
    for la, lo, ak, s, ds, m in loaded.get(date, ()):
        if ak == k and (s == sid or near(lat, lon, la, lo)) and (('sediment' in m) == (media == 'Sediment')):
            return ds
    return None

# ---------- CEDEN ----------
ccols = ['rb', 'Program', 'ParentProject', 'Project', 'StationName', 'StationCode', 'SampleDate', 'CollectionTime',
         'LocationCode', 'CollectionDepth', 'SampleTypeCode', 'CollectionReplicate', 'ResultsReplicate', 'LabSampleID',
         'SampleID', 'MatrixName', 'MethodName', 'DW_AnalyteName', 'Unit', 'Result', 'MDL', 'RL', 'ResultQualCode',
         'QACode', 'DataQuality', 'Datum', 'Latitude', 'Longitude', 'FractionName', 'isQA', 'ResultsComments']
sel = ', '.join(ccols)
ced = fetch(con, f'select {sel} from ced union all select {sel} from cpre')
ceden_index = collections.defaultdict(list)
for r in ced:
    ds = f'ca_{AREA[r["rb"]]}_ceden'
    S = stats[ds]
    S['raw'] += 1
    d = str(r['SampleDate'])[:10]
    if d < SURFACE_FROM:
        S['before_window'] += 1; continue
    a = r['DW_AnalyteName'].strip()
    unit = r['Unit'] or ''
    lab = r['LabSampleID'] or ''
    com = r['ResultsComments'] or ''
    if r['isQA'] == 'True' or r['Program'] == 'Associated QA' or r['SampleTypeCode'] not in ('Grab', 'Integrated', 'Not Recorded'):
        S['excluded_qc'] += 1; continue
    if (r['ResultsReplicate'] or 1) > 1 or (r['CollectionReplicate'] or 1) > 1 or re.search(r'-MSD?\d*$', lab) or re.match(r'PR \d', com):
        S['excluded_qc'] += 1; continue
    if nf.surrogate(a, unit):
        S['excluded_surrogate'] += 1; continue
    if nf.non_pesticide(a):
        S['excluded_non_pesticide'] += 1; continue
    if r['DataQuality'] == 'Reject record':
        S['excluded_rejected'] += 1; continue
    q = (r['ResultQualCode'] or '').strip()
    v = num(r['Result'])
    val = fmt(r['Result'])
    qa = ['CEDEN', 'region=%d' % r['rb']]
    if q == 'ND':
        st = 'non_detect'
        if v is None or v <= 0:
            val = 'ND'
    elif q == 'DNQ':
        if v is None or v < 0:
            S['excluded_not_reported'] += 1; continue
        if v == 0:
            st = 'estimated_detect'; val = None; qa.append('dnq_without_value')
        else:
            st, note = nf.estimated(val, lim(r['RL']))
            if note: qa.append(note)
    elif q == '=' and v is not None and v >= 0:
        if v == 0 and 'Sums include detected data only' in com:
            st = 'non_detect'; val = 'ND'; qa.append('calculated_sum_no_detections')
        elif v == 0:
            st = 'reported_zero'
        else:
            st = 'detect'
    else:
        S['excluded_not_reported'] += 1; continue
    m = r['MatrixName'] or ''
    hold = None
    if m in ('samplewater', 'samplewater, <0.45 um'):
        med = 'Water'
    elif m == 'runoff':
        med = 'Runoff'
    elif m == 'sediment':
        med = 'Sediment'
    elif m == 'groundwater':
        med = 'Groundwater'
    else:
        med, hold = m, 'unknown_medium'
    if 'wastewater' in (r['ParentProject'] or '').lower():
        med, hold = 'Wastewater', 'wastewater_or_septic'
    sid = r['StationCode'].strip()
    lat, lon = r['Latitude'], r['Longitude']
    rl, mdl = num(r['RL']), num(r['MDL'])
    if not hold:
        if lat == 33 and lon == -117:
            hold = 'placeholder_coordinates'
        elif r['SampleTypeCode'] == 'Not Recorded':
            hold = 'unclear_sample_type'
        elif st == 'reported_zero':
            hold = 'suspected_miscoded_nondetect'
        elif 'dnq_without_value' in qa and r['Project'] == 'SMCWPPP Pesticides and Toxicity Monitoring WY2023':
            hold = 'suspected_miscoded_nondetect'
        elif unit == 'ng/L' and rl is not None and 0 < rl < 0.1 and st in ('detect', 'estimated_detect'):
            hold = 'unit_mixup'
        elif st == 'detect' and mdl is not None and mdl > 0 and v < mdl:
            hold = 'suspected_miscoded_nondetect'
    hit = loaded_hit(d, lat, lon, a, sid, med)
    if hit:
        S['overlap_loaded_' + hit] += 1; continue
    if r['Project']: qa.append('project=' + r['Project'])
    if r['QACode'] and r['QACode'] != 'None': qa.append('QACode=' + r['QACode'])
    if r['DataQuality']: qa.append('DataQuality=' + r['DataQuality'])
    if r['Datum']: qa.append('datum=' + r['Datum'])
    prog = re.sub(r'\s+', ' ', r['Program'] or '').strip()
    agency = CEDEN_AGENCY.get(r['Program'], CEDEN_AGENCY.get(prog, prog))
    name = CEDEN_NAMES.get(sid) or re.sub(r'\s+', ' ', (r['StationName'] or '').replace('_', ' ')).strip()
    ident = (sid, d, str(r['CollectionTime']), str(r['LocationCode']), str(r['CollectionDepth']), lab, m,
             r['MethodName'], a, r['FractionName'])
    add(ds, 'ceden', ident, qa, hold, agency=agency, station_id=sid, station_name=name or None,
        sample_id=nf.T(lab) or nf.T(r['SampleID']), sample_date=d, media=med, sample_type=r['SampleTypeCode'],
        analyte=a, result_reported=val, numeric_value=val if num(val) is not None else None, qualifier=q,
        detect_status=st, reporting_limit=lim(r['RL']), mdl=lim(r['MDL']), unit=unit or None,
        method=nf.T(r['MethodName']), fraction=nf.T(r['FractionName']), latitude=repr(lat), longitude=repr(lon))
    ppb = None
    if v is not None and st in ('detect', 'estimated_detect'):
        ppb = v / 1000 if unit == 'ng/L' else v * 1000 if unit.startswith('mg/') else v
    ceden_index[(d, 'Water' if med == 'Runoff' else med)].append((lat, lon, akey(a), ppb, st))

# ---------- SURF ----------
def surf_analyte(a):
    up = {'2,4-d': '2,4-D', '2,4-db': '2,4-DB', '2,4,5-t': '2,4,5-T', 'ddt': 'DDT', 'dde': 'DDE', 'ddd': 'DDD',
          'ddvp': 'DDVP', 'deet': 'DEET', 'dbcp': 'DBCP', 'epn': 'EPN', 'eptc': 'EPTC', 'mcpa': 'MCPA', 'tepp': 'TEPP'}
    up.update({'1,3-dichloropropene (1,3-d)': '1,3-Dichloropropene', '1h-1,2,4-triazole': '1H-1,2,4-Triazole',
               '3-hydroxycarbofuran': '3-Hydroxycarbofuran', '3-phenoxybenzoic acid': '3-Phenoxybenzoic acid'})
    if a in up: return up[a]
    return a[0].upper() + a[1:]

def surf_rows(table, where):
    return fetch(con, f'select * from {table} where {where}')

seen_surf = set()
def do_surf(r, ds, med):
    S = stats[ds]
    a0 = (r['Chemical Name'] or '').strip()
    if a0.lower() in SURF_NON_PESTICIDE or nf.non_pesticide(a0):
        S['excluded_non_pesticide'] += 1; return
    stype = r['Sample Type'] or ''
    if 'duplicate' in stype.lower():
        S['excluded_qc'] += 1; return
    d = r['Sample Date'][:10]
    lat, lon = float(r['Latitude']), float(r['Longitude'])
    code = r['Site Code']
    v = num(r['Concentration PPB'])
    trace = r['Trace Flag'] == 't'
    src = r['Data Source']
    qa = ['SURF', 'surf_source=' + src, 'surf_study=' + r['Study CD']]
    loq, mdl = lim(r['Level of Quantification PPB']), lim(r['Method Detection Level PPB'])
    if v is None or v < 0:
        S['excluded_not_reported'] += 1; return
    if trace:
        st, val, qual = 'estimated_detect', None, 'trace'
        qa.append('trace_below_loq_without_value')
    elif v == 0:
        st, val, qual = 'non_detect', 'ND', 'SURF 0'
    else:
        st, val, qual = 'detect', fmt(r['Concentration PPB']), None
    a = surf_analyte(a0)
    hit = loaded_hit(d, lat, lon, a, code, med)
    if hit:
        S['overlap_loaded_' + hit] += 1; return
    k = akey(a)
    for la, lo, ak, ppb, cst in ceden_index.get((d, med), ()):
        if ak == k and near(lat, lon, la, lo):
            S['same_place_day_as_ceden'] += 1
            if ppb is not None and v > 0 and abs(ppb - v) <= 1e-6 * max(1, v):
                S['overlap_ceden_exact'] += 1; return
            break
    sid = 'SURF-' + code
    name = SURF_NAMES.get(code) or re.sub(r'\s+', ' ', r['Site Name'] or '').strip()
    name = re.sub(r'\s*\(DPR urban site ID: ?(\w+)\)', r' (\1)', name)
    name = re.sub(r'^DPR study 172 Site (\w): (.*)$', r'\2 (site \1)', name)
    agency = {'DPR': 'California Department of Pesticide Regulation', 'USGS': 'USGS California'}.get(src) or re.sub(r'\s*\(Tribal\)$', '', r['Agency'])
    if r['Storm Flag'] == 'Y': qa.append('storm')
    frac = 'Filtered' if 'filtered' in stype.lower() else 'Whole' if 'whole' in stype.lower() else None
    hold = 'unclear_sample_type' if stype == 'Sample-type unknown' else None
    add(ds, 'surf', (r['Record ID'],), qa, hold, agency=agency, station_id=sid, station_name=name or None,
        sample_id=f'{sid}-{d}', sample_date=d, media=med, sample_type=stype.replace(' (for SED table)', '') or None,
        analyte=a, result_reported=val, numeric_value=val if num(val) is not None else None, qualifier=qual,
        detect_status=st, reporting_limit=loq, mdl=mdl, unit='ppb', fraction=frac,
        latitude=r['Latitude'], longitude=r['Longitude'])

for table, med in (('swr', 'Water'), ('ssr', 'Sediment')):
    for r in fetch(con, f'select * from {table}'):
        ds = f'ca_{AREA[r["rb"]]}_surf'
        S = stats[ds]
        S['raw'] += 1
        if r['Sample Date'] < SURFACE_FROM:
            S['before_window'] += 1; continue
        if r['Data Source'] == 'CEDEN':
            S['surf_ceden_copy_skipped'] += 1; continue
        if med == 'Sediment' and not r['Sample Type'].startswith('bed sediment'):
            S['excluded_other_sediment_type'] += 1; continue
        do_surf(r, ds, med)

for r in surf_rows('so', '"Study CD"=\'468\''):
    stats['ca_dpr_study172_surf']['raw'] += 1
    do_surf(r, 'ca_dpr_study172_surf', 'Water')

# ---------- drinking water ----------
dcon = con
sabl_path = W / 'sabl.json'
if not sabl_path.exists():
    ids = [x[0] for x in dcon.execute(f"""select distinct "Water System Number" from dw2 where d>='{DRINK_FROM}' and "Federal Water System Classification"='C' order by 1""").fetchall()]
    got = {}
    for i in range(0, len(ids), 60):
        for k in range(4):
            try:
                got.update(bpl.sabl_centroids(ids[i:i + 60])); break
            except Exception:
                time.sleep(3)
        else:
            raise SystemExit('SABL lookup failed')
    sabl_path.write_text(json.dumps(got))
sabl = json.loads(sabl_path.read_text())
shown = bpe.load_plumas_pwsids(bpe.ROOT / bpe.PLUMAS_PWS_PATH) | set(bpe.load_pws_lookup(bpe.ROOT / bpe.PWS_LOOKUP_PATH))
shown |= {bpe.pwsid_for(r) for r in prior if bpe.pwsid_for(r)}
dmap = CFG['sdwis_pesticides']
NEUTRAL = set(CFG['neutral_pwsids'])
scope = sorted(a for a in set(dmap.values()) if nf.group(a) == 'herbicide' or a in DRINK_EXTRA_HERB or a in DRINK_FUMIGANTS)
DS = 'ca_bay_socal_sdwis'
S = stats[DS]
S['raw_pesticide_rows_2023_2026'] = dcon.execute('select count(*) from dw').fetchone()[0]
S['before_window'] = dcon.execute(f"select count(*) from dw where d<'{DRINK_FROM}'").fetchone()[0]
inwin = dcon.execute(f"select count(*) from dw where d>='{DRINK_FROM}'").fetchone()[0]
drows = fetch(dcon, f"""select * from dw2 where d>='{DRINK_FROM}' and "Federal Water System Classification"='C'""")
S['excluded_inactive_or_not_community'] = inwin - len(drows)
groups = collections.defaultdict(list)
nosabl, skipped = set(), set()
for r in drows:
    if r['an'] not in scope:
        S['outside_analyte_scope'] += 1; continue
    p = r['Water System Number']
    if p in shown:
        S['already_shown_system'] += 1; skipped.add(p); continue
    if p not in sabl:
        S['no_service_area_boundary'] += 1; nosabl.add(p); continue
    groups[(p, r['an'])].append(r)

def tcase(s):
    keep = {'MWD', 'MWC', 'CSA', 'CSD', 'GSWC', 'SCV', 'II', 'CWD', 'CWWD', 'WWD', 'VWD', 'CWSC', 'PUD', 'DWP', 'US', 'SD', 'IDA', 'BDVWA', 'CLAWA', 'III', 'RV', 'MHP', 'MHC', 'MHE', 'HOA', 'PUC', 'SID', 'CDF', 'CC', 'WC', 'WD', 'UCSC', 'LLC', 'LADWP', 'EBMUD', 'SFPUC', 'CCWD', 'SMWD', 'IRWD', 'EMWD', 'CVWD', 'AFB', 'USMC', 'USN', 'JPA', 'SPV', 'LBRID', 'ELA', 'WTP', 'ID', 'I.D.', 'U.S.N.,', 'TT', 'DBA', 'MH'}
    out = []
    for w in s.split():
        if w in keep: out.append(w)
        else:
            parts = re.split(r'([-/:(])', w)
            out.append(''.join(x if x in keep else x[:1].upper() + x[1:].lower() for x in parts))
    return re.sub(r' (Of|And|The|At|In|On)\b', lambda m: ' ' + m.group(1).lower(), ' '.join(out))

def drink_medium(ft, point):
    n = (point or '').upper()
    if ft == 'SS' and re.search(r'MONITORING|SENTINEL|^LMW-', n):
        return 'Monitoring site water'
    if re.search(r'\bRAW\b|INFLUENT|INTAKE', n):
        return 'Untreated well water' if ft == 'WL' else 'Untreated source water'
    if re.search(r'TREATED|TRTD|TRTED|EFFLUENT|\bEFF\b|FINISHED|FINAL BLEND', n) or ft == 'DS':
        return 'Treated'
    if ft == 'WL' or (ft in ('CH', 'SS') and 'WELL' in n):
        return 'Untreated well water'
    if ft == 'SP':
        return 'Untreated spring water'
    if ft == 'IN':
        return 'Untreated source water'
    return 'Water system sample'

for (p, a), g in sorted(groups.items()):
    assert {r['Units of Measure'] for r in g} == {'UG/L'}, (p, a)
    dets = [r for r in g if r['Less Than Reporting Level'] == 'N' and (num(r['Result']) or 0) > 0]
    if dets:
        r = max(dets, key=lambda r: (num(r['Result']), r['d'], r['Sample Time'] or '', r['PS Code']))
        st, val, qual = 'detect', r['Result'], None
    else:
        r = max(g, key=lambda r: (r['d'], r['Sample Time'] or '', r['PS Code']))
        st, val, qual = 'non_detect', '< reporting level', 'Less Than Reporting Level'
    S['other_results_not_selected'] += len(g) - 1
    hits = sabl[p]
    lat = round(sum(h['lat'] for h in hits) / len(hits), 5)
    lon = round(sum(h['lon'] for h in hits) / len(hits), 5)
    raw = r['Water System Name']
    county = r['Principal County Served'].title()
    name = f'Small community water system, {county} County' if p in NEUTRAL else tcase(raw)
    ft = r['Facility Type']
    med = drink_medium(ft, r['Sampling Point Name'])
    qa = ['SDWIS', 'location=service_area_centroid', 'facility_type=' + ft, f'results_in_window={len(g)}',
          f'detections_in_window={len(dets)}']
    if r['MCL']: qa.append('mcl=' + fmt(float(r['MCL'])))
    if r['DLR']: qa.append('dlr=' + fmt(float(r['DLR'])))
    add(DS, 'sdwis', (r['PS Code'], str(r['d']), r['Sample Time'], r['Analyte Code']), qa, None,
        agency='State Water Board Division of Drinking Water', station_id=p, station_name=name,
        sample_id=f'{r["PS Code"]}-{r["d"]}', sample_date=str(r['d']), media=med, sample_type=r['Sample Type'],
        analyte=a, analyte_group='pesticide' if a in DRINK_FUMIGANTS else 'herbicide',
        result_reported=val, numeric_value=val if st == 'detect' else None, qualifier=qual, detect_status=st,
        reporting_limit=lim(r['Reporting Level']), unit='ug/L', method=nf.T(r['Method']),
        latitude=f'{lat:.5f}', longitude=f'{lon:.5f}')

# ---------- keys ----------
seen = collections.Counter()
for r in rows:
    digest = hashlib.sha256('\x1f'.join(str(x or '') for x in (r['station_id'],) + tuple(r['_ident'])).encode()).hexdigest()[:20]
    path = f'{r["_source"]}:{digest}'
    seen[(r['dataset'], path)] += 1
    n = seen[(r['dataset'], path)]
    r['source_path'], r['source_line'] = path, n
    r['result_key'] = f'{r["dataset"]}|{path}|{n}'
    del r['_source'], r['_ident']
    S = stats[r['dataset']]
    S['rows'] += 1
    S['status_' + r['detect_status']] += 1
rows.sort(key=lambda r: (r['dataset'], r['station_id'], r['sample_date'], r['sample_id'] or '', r['analyte'], r['result_key']))
assert len({r['result_key'] for r in rows}) == len(rows)

buf = io.StringIO()
w = csv.DictWriter(buf, fieldnames=COLUMNS, lineterminator='\n')
w.writeheader(); w.writerows(rows)
with open(ARGS.out, 'wb') as fh, gzip.GzipFile(filename='', mode='wb', fileobj=fh, mtime=0, compresslevel=9) as gz:
    gz.write(buf.getvalue().encode())

summary = {}
by = collections.defaultdict(list)
for r in rows: by[r['dataset']].append(r)
for ds, rs in sorted(by.items()):
    summary[ds] = {'sites': len({r['station_id'] for r in rs}), 'rows': len(rs),
                   'first': min(r['sample_date'] for r in rs), 'last': max(r['sample_date'] for r in rs),
                   'media': dict(collections.Counter(r['media'] for r in rs)),
                   'counts': dict(sorted(stats[ds].items()))}
meta = {'rows': len(rows), 'surface_from': SURFACE_FROM, 'drinking_from': DRINK_FROM,
        'drinking_analytes': scope, 'drinking_systems_without_boundary': len(nosabl),
        'drinking_systems_already_shown': len(skipped), 'datasets': summary}
Path(ARGS.stats).write_text(json.dumps(meta, indent=1) + '\n')
for ds, s in summary.items():
    print(ds, s['sites'], s['rows'], s['first'], s['last'], s['media'], s['counts'])
print('total', len(rows), 'nosabl', len(nosabl))
