#!/usr/bin/env python3
"""Build the county-level summary and county boundaries used by the map's county layer.

Outputs
  data/county_summary.json          one entry per California county (all 58)
  data/boundaries/ca_counties.geojson  (only with --boundaries) simplified county polygons

Inputs
  * The site database (Supabase, table applications), read-only. The grouped counts are
    taken with the SQL in DB_SQL below. Pass a saved JSON result of that query with
    --db-json FILE; otherwise, if the environment variable DATABASE_URL is set and psql
    is installed, the script runs the query itself. Nothing is written to the database.
  * Committed repo files: records received but not loaded (NCTD, OCWD, Sacramento County
    DOT, Caltrans District 3 and District 11), the staged CDPR PUR 2025 summary,
    data/operator_coverage.json and data/records_requests.json.

Rules kept here: amounts stay in the unit the agency reported. Nothing is converted
between units, and pounds of active ingredient are only shown where the source reports
them (unit "lbs"). No number is estimated.

Unplaced reasons, added without changing the existing fields
  no_location  unmapped rows whose source is PUR, whose loc_quality is
               unmapped-countywide, or whose land_type is a non-farm class
               (roadside, municipal, utility, railroad, special_district, other)
  unmatched    other loaded rows with no map point
  held         held_rows already stored on the county
  unmapped_lbs / unmapped_amounts  pounds and other amounts on unmapped rows only,
               and only when the unit is stored. Amounts on mapped rows are left out.

The extra columns come from public.applications (loc_quality, land_type, amount, unit).
If a saved --db-json file lacks those columns, the older grouping still builds.

Usage
  python3 build/gen_county_summary.py --db-json groups.json [--boundaries census.geojson]

When groups.json is an object, db_groups is the DB_SQL result and california holds the
unplaced-records detail (pounds on placed and unplaced rows, unplaced rows by reason and
by use type, and public operators among unplaced rows). Those fields are copied onto each
county as unplaced_detail, and california.statewide is copied to the top level as
unplaced_detail_statewide. A plain list is still read as the DB_SQL result alone.

Use-type mapping for unplaced_detail.unplaced_by_use_type (California)
The PUR site code is stored in applications.activity. Checked in this order:
  1. Written site names: PUBLIC HEALTH -> public health; LANDSCAPE MAIN, LANDSCAPE/PARK,
     30 LANDSCAPE MAIN -> landscape maintenance; VERTEBRATE CTRL -> vertebrate pest control;
     RIGHTS OF WAY, Right of Way Maintenance -> rights-of-way;
     COMMERCIAL STORAGES OR WAREHOUSES -> other non-farm.
  2. Numeric site codes:
       10, 11                         structural pest control
       30                             landscape maintenance
       40                             rights-of-way
       50                             public health
       80                             vertebrate pest control
       60, 100                        regulatory pest control
       90, 91                         fumigation (commodity or other)
       99                             research commodity
       63000, 63001, 63002, 68002     residential
       65000, 65011, 65012, 65014, 65015, 65021, 65026, 65029,
       65503, 65505, 65510, 99505     water areas and water systems
       151-156 (nurseries), 60000, 61000, 61001, 61006, 61007, 61008,
       66000, 66002, and other commodity codes 1000-59999
                                      farm use without a field location
       30000, 30005                   forestry
       64500, 67000-67003, 67009, 68010, 69000, 71000, 72000, 74000,
       77000, 77004                   other non-farm
  3. land_type when no site code decides it: roadside, railroad, utility -> rights-of-way;
     ag, rangeland -> farm use without a field location; forestry -> forestry.
  4. cpra-caltrans sources -> rights-of-way.
  5. land_type other, municipal, special_district, federal -> other non-farm.
  6. Anything else, including site codes -1 and 999999 -> use type not recorded.
Held records: caltrans-d10 and caltrans-d11 -> rights-of-way; ocwd and
fmfcd-herbicide-unplaced -> water areas and water systems; otherwise not recorded.

Pounds in unplaced_detail count only rows whose stored unit is "lbs" and whose amount is
not null. Other rows are counted in lbs_unknown_rows. Nothing is converted or estimated.
Operators are named only when the name is a public body (government, district, public
university, school district, public utility). Private operators are counted without names.

Save groups.json with the SQL in DB_SQL. Do not run that query from an automated
change unless the owner asks; this file can be rebuilt later from a saved result.
"""
import argparse, csv, json, os, re, subprocess, sys, datetime
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INC = os.path.join(ROOT, 'data', 'incoming', '2026-12')

DB_SQL = """
select county, source, (lat is not null and lon is not null) mapped, coalesce(unit,'') unit,
       coalesce(loc_quality,'') loc_quality, coalesce(land_type,'') land_type,
       count(*) n, round(sum(coalesce(amount,0))::numeric,2) amt, min(year) y0, max(year) y1,
       min(to_date(nullif(date,''),'MM/DD/YYYY')) d0, max(to_date(nullif(date,''),'MM/DD/YYYY')) d1,
       round(sum(coalesce(acres,0))::numeric,1) acres
from applications where year between 2020 and 2026
group by 1,2,3,4,5,6 order by 1,2,3,4,5,6
""".strip()

# Older saved query results without loc_quality / land_type still load.
DB_SQL_LEGACY = """
select county, source, (lat is not null and lon is not null) mapped, coalesce(unit,'') unit,
       count(*) n, round(sum(coalesce(amount,0))::numeric,2) amt, min(year) y0, max(year) y1,
       min(to_date(nullif(date,''),'MM/DD/YYYY')) d0, max(to_date(nullif(date,''),'MM/DD/YYYY')) d1,
       round(sum(coalesce(acres,0))::numeric,1) acres
from applications where year between 2020 and 2026
group by 1,2,3,4 order by 1,2,3,4
""".strip()

PUR_SOURCES = {'pur', 'pur-cac-alameda', 'pur-cac-stanislaus', 'pur-cac-plumas'}
NO_LOCATION_LAND = {'roadside', 'municipal', 'utility', 'railroad', 'special_district', 'other'}

SOURCE_LABELS = {
    'pur': 'CDPR Pesticide Use Reports (PUR)',
    'pur-cac-alameda': 'Alameda County Agricultural Commissioner use reports',
    'pur-cac-stanislaus': 'Stanislaus County Agricultural Commissioner use reports',
    'pur-cac-plumas': 'Plumas County Agricultural Commissioner use reports',
    'facts': 'USDA Forest Service FACTS chemical treatments',
    'cpra-caltrans-d3': 'Caltrans District 3 roadside herbicide work orders (records request R056711)',
    'cpra-alpine-ag': 'Alpine County monthly summary use reports from the El Dorado County Agricultural Commissioner (CPRA)',
    'cpra-amador-pw': 'Amador County Transportation and Public Works pesticide use reports (CPRA)',
    'cpra-butte-pw': 'Butte County Public Works pesticide use reports (CPRA)',
    'cpra-caltrans-d12': 'Caltrans District 12 roadside herbicide work orders (records request R056701)',
    'cpra-colusa-ag': 'Colusa County Department of Agriculture use reports (CPRA)',
    'cpra-el-dorado-ag': 'El Dorado County Agricultural Commissioner use reports (CPRA)',
    'cpra-fmfcd': 'Fresno Metropolitan Flood Control District Pesticide Use Report forms (records request)',
    'cpra-glenn-pw': 'Glenn County Public Works Agency pesticide use reports (CPRA)',
    'cpra-kings-pw': 'Kings County Public Works pesticide use reports (CPRA)',
    'cpra-madera-ag': 'Madera County Agricultural Commissioner use reports',
    'cpra-mariposa-pw': 'Mariposa County Department of Public Works pesticide use reports (CPRA)',
    'cpra-metrolink': 'Metrolink (Southern California Regional Rail Authority) right-of-way spray reports',
    'cpra-midpen': 'Midpeninsula Regional Open Space District pesticide use reports (CPRA)',
    'cpra-moreno-valley-mariposa': 'Mariposa Landscapes monthly use log for the City of Moreno Valley (PRA1221-162)',
    'cpra-moreno-valley-parks': 'City of Moreno Valley Parks monthly use reports (PRA1221-162)',
    'cpra-nctd': 'North County Transit District (NCTD) contractor pesticide use (records request NC-42000)',
    'cpra-nevada-ag': 'Nevada County Agricultural Commissioner use reports (CPRA)',
    'cpra-nevada-ag-2026-12-29': 'Nevada County Agricultural Commissioner use reports, expanded release C008653-121426',
    'cpra-paradise-pw': 'Town of Paradise pesticide use reports (CPRA)',
    'cpra-placer-ag': 'Placer County Agricultural Commissioner use reports (CPRA)',
    'cpra-rcfcwcd': 'Riverside County Flood Control and Water Conservation District pesticide use reports (CPRA)',
    'cpra-redding-parks': 'City of Redding parks monthly use rows (PRR-2026-802)',
    'cpra-redding-reu': 'City of Redding / Redding Electric Utility (PRR-2026-732)',
    'cpra-sac-dot': 'Sacramento County Department of Transportation pesticide use reports (CPRA)',
    'cpra-sac-dwr': 'Sacramento County Department of Water Resources pesticide use reports (CPRA)',
    'cpra-san-mateo-ag': 'San Mateo County Agriculture/Weights & Measures monthly summary use reports (CPRA)',
    'cpra-santa-cruz-ag': 'Santa Cruz County Agricultural Commissioner use reports (CPRA)',
    'cpra-sbcwd': 'San Benito County Water District contractor use reports (CPRA)',
    'cpra-sd-dpw': 'County of San Diego Department of Public Works (Roadside Vegetation Management Program) pesticide use reports (CPRA)',
    'cpra-sf-environment': 'San Francisco Environment Department integrated pest management records (CPRA)',
    'cpra-shasta-ag': 'Shasta County Department of Agriculture monthly summaries (records request #26-2510)',
    'cpra-shasta-ag-dpw': 'Shasta County Department of Public Works spray logs (records request #26-2510)',
    'cpra-shasta-redding-spray': 'Redding Spray Service monthly summaries for Shasta County Public Works (records request #26-2510)',
    'cpra-sj-pw': 'San Joaquin County Department of Public Works pesticide use reports (CPRA)',
    'cpra-solano-pw': 'Solano County Public Works pesticide use records (CPRA)',
    'cpra-stanislaus-pw': 'Stanislaus County Department of Public Works pesticide use reports (CPRA)',
    'cpra-ukiah': 'City of Ukiah pesticide use records (PRA #26-261)',
    'cpra-yolo-ag': 'Yolo County Department of Agriculture roadside weed control use reports (CPRA)',
    'cpra-yolo-county-ag': 'Yolo County Department of Agriculture use reports (CPRA)',
    'cpra-yuba-water': 'Yuba Water Agency pesticide use reports (CPRA)',
}

# Received datasets that are now in the database: they are counted from the database rows above,
# so they are no longer listed as "received, not loaded".
LOADED_IN_DB = {'caltrans-d3', 'pur-2025'}

UNIT_WORDS = {'lbs': 'lb active ingredient', 'acres': 'acres treated'}


def rd(path):
    with open(path, encoding='utf-8-sig', newline='') as fh:
        return list(csv.DictReader(fh))


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def r2(v):
    return round(v + 0.0, 2)


DETAIL = None


def load_db(args):
    global DETAIL
    if args.db_json:
        with open(args.db_json, encoding='utf-8') as fh:
            data = json.load(fh)
        if isinstance(data, dict):
            DETAIL = data.get('california')
            return data['db_groups']
        return data
    url = os.environ.get('DATABASE_URL')
    if not url:
        sys.exit('Need --db-json FILE (saved result of DB_SQL) or DATABASE_URL for a read-only query.')
    out = subprocess.run(['psql', url, '-X', '-A', '-t', '-c',
                          "select coalesce(json_agg(t), '[]'::json) from (" + DB_SQL + ") t"],
                         check=True, capture_output=True, text=True).stdout
    return json.loads(out)


def unplaced_reason(row):
    """Classify one unmapped group. Existing columns only; nothing is estimated."""
    source = row.get('source') or ''
    loc = str(row.get('loc_quality') or '').strip().lower()
    land = str(row.get('land_type') or '').strip().lower()
    if source in PUR_SOURCES or loc == 'unmapped-countywide' or land in NO_LOCATION_LAND:
        return 'no_location'
    if not loc and not land and source in PUR_SOURCES:
        return 'no_location'
    return 'unmatched'


def add_amount(lst, unit, amount, rows):
    for a in lst:
        if a['unit'] == unit:
            a['amount'] = r2(a['amount'] + amount)
            a['rows'] += rows
            return
    lst.append({'unit': unit, 'amount': r2(amount), 'rows': rows})


def build(db_rows):
    counties = {}
    boundaries = json.load(open(os.path.join(ROOT, 'data', 'boundaries', 'ca_counties.geojson'), encoding='utf-8'))
    names = [f['properties']['county'] for f in boundaries['features']]
    assert len(names) == 58, names
    regions = {}
    for n in names:
        counties[n] = {'rows': 0, 'mapped': 0, 'unmapped': 0, 'sources': [], 'held': []}

    # ---- database rows, grouped by county / source / mapped / unit
    grp = defaultdict(dict)
    for r in db_rows:
        c = r['county']
        if c not in counties:
            continue
        key = r['source']
        s = grp[c].setdefault(key, {'id': key, 'label': SOURCE_LABELS.get(key, key), 'status': 'loaded',
                                    'rows': 0, 'mapped': 0, 'unmapped': 0, 'y0': None, 'y1': None,
                                    'd0': None, 'd1': None, 'amounts': [], 'unmapped_amounts': [],
                                    'unplaced_reasons': {'no_location': 0, 'unmatched': 0, 'held': 0},
                                    'acres': 0.0})
        n = int(r['n'])
        s['rows'] += n
        s['mapped' if r['mapped'] else 'unmapped'] += n
        if not r['mapped']:
            s['unplaced_reasons'][unplaced_reason(r)] += n
        s['y0'] = r['y0'] if s['y0'] is None else min(s['y0'], r['y0'])
        s['y1'] = r['y1'] if s['y1'] is None else max(s['y1'], r['y1'])
        if r.get('d0'):
            s['d0'] = r['d0'] if s['d0'] is None else min(s['d0'], r['d0'])
        if r.get('d1'):
            s['d1'] = r['d1'] if s['d1'] is None else max(s['d1'], r['d1'])
        s['acres'] += float(r.get('acres') or 0)
        unit = r['unit']
        if unit:
            add_amount(s['amounts'], unit, float(r['amt'] or 0), n)
            if not r['mapped']:
                add_amount(s['unmapped_amounts'], unit, float(r['amt'] or 0), n)
        elif key == 'pur':
            add_amount(s['amounts'], '(no amount reported)', 0.0, n)
    for c, srcs in grp.items():
        for s in srcs.values():
            s['acres'] = round(s['acres'], 1)
            if not s['acres']:
                del s['acres']
            s['amounts'].sort(key=lambda a: -a['rows'])
            s['unmapped_amounts'].sort(key=lambda a: -a['rows'])
            if not s['unmapped_amounts']:
                del s['unmapped_amounts']
            if not s['unmapped']:
                del s['unplaced_reasons']
            counties[c]['sources'].append(s)
            counties[c]['rows'] += s['rows']
            counties[c]['mapped'] += s['mapped']
            counties[c]['unmapped'] += s['unmapped']

    def held(c, item):
        if c in counties:
            counties[c]['held'].append(item)

    # ---- NCTD (San Diego County): station use lines, product fluid ounces
    n1 = rd(os.path.join(INC, 'nctd', 'nctd-station-use-lines-2023-2026.csv'))
    n2 = rd(os.path.join(INC, 'nctd', 'nctd-santa-fe-station-log-2022-2026.csv'))
    months = sorted([r['period'] for r in n1 if r['period']] + [r['report_month'] for r in n2 if r['report_month']])
    oz = sum(num(r['amount_oz_product']) or 0 for r in n1) + sum(num(r['amount_oz_product']) or 0 for r in n2)
    apps = sum(int(num(r['applications']) or 0) for r in n1)
    held('San Diego', {
        'id': 'nctd', 'label': 'North County Transit District (NCTD) contractor pesticide use',
        'status': 'received, not loaded', 'rows': len(n1) + len(n2),
        'rows_note': '%d station lines from monthly summary reports and %d Santa Fe Depot station log lines' % (len(n1), len(n2)),
        'm0': months[0], 'm1': months[-1],
        'amounts': [{'unit': 'oz product', 'amount': r2(oz), 'rows': len(n1) + len(n2)}],
        'applications': apps,
        'applications_note': 'applications counted on the monthly summary lines only',
        'note': 'No coordinates in the release, so these rows cannot be dots. Amounts are fluid ounces of product as written; pounds of active ingredient are not derived.',
        'files': 'data/incoming/2026-12/nctd/'})

    # ---- OCWD: product ounces, county as written on the sheet
    ow = rd(os.path.join(INC, 'ocwd', 'ocwd-pesticide-use-2020-2026.csv'))
    by = defaultdict(list)
    for r in ow:
        by[r['county_as_written'].strip()].append(r)
    for c, rows in by.items():
        ds = sorted(r['application_date'] for r in rows if r['application_date'])
        held(c, {
            'id': 'ocwd', 'label': 'Orange County Water District monthly pesticide use records',
            'status': 'received, not loaded', 'rows': len(rows),
            'rows_note': 'product-amount rows whose sheet writes the county as ' + c,
            'd0': ds[0] if ds else None, 'd1': ds[-1] if ds else None,
            'amounts': [{'unit': 'oz product', 'amount': r2(sum(num(r['amount_oz']) or 0 for r in rows)), 'rows': len(rows)}],
            'note': 'Basin maintenance records with no coordinates. Amounts are fluid ounces of product from the TOTAL OZ column; pounds of active ingredient are not derived.',
            'files': 'data/incoming/2026-12/ocwd/'})

    # ---- Sacramento County DOT monthly summaries
    sd = rd(os.path.join(INC, 'sacramento-dot', 'sacramento-dot-monthly-summary-2021-2026-accepted.csv'))
    for label, years, note in [
        ('2026', {'2026'}, 'Monthly summary lines for January-November 2026, not yet in any CDPR release. No site, road or coordinate, so county level only. The county reports product quantity, not pounds of active ingredient.'),
        ('2021-2025', {'2021', '2022', '2023', '2024', '2025'}, 'Already reported in CDPR PUR (PUR 2021-2025 is in the database). Shown for reference only; do not add to the PUR totals.'),
    ]:
        rows = [r for r in sd if r['source_year_file'] in years]
        if not rows:
            continue
        amts = []
        for r in rows:
            add_amount(amts, (r['Quantity Units'] or '').lower() + ' product', num(r['Quantity Used']) or 0, 1)
        amts.sort(key=lambda a: -a['rows'])
        ms = sorted(r['Month/Year'][:7] for r in rows)
        held('Sacramento', {
            'id': 'sacramento-dot-' + label, 'label': 'Sacramento County Department of Transportation monthly summaries, ' + label,
            'status': 'received, not loaded', 'rows': len(rows), 'm0': ms[0], 'm1': ms[-1],
            'amounts': amts, 'applications': sum(int(num(r['# Appl.']) or 0) for r in rows),
            'note': note, 'files': 'data/incoming/2026-12/sacramento-dot/'})

    # ---- Caltrans District 3 product lines
    d3 = [] if 'caltrans-d3' in LOADED_IN_DB else rd(os.path.join(INC, 'caltrans-d3', 'caltrans-d3-2020-2026.csv'))
    by = defaultdict(list)
    for r in d3:
        by[r['county']].append(r)
    for c, rows in by.items():
        ys = sorted(int(r['year']) for r in rows if r['year'])
        placed = sum(1 for r in rows if r['lat'] and r['lon'])
        lbs_rows = [r for r in rows if r['unit'] == 'lbs']
        held(c, {
            'id': 'caltrans-d3', 'label': 'Caltrans District 3 roadside herbicide work orders',
            'status': 'received, not loaded', 'rows': len(rows), 'placed': placed, 'unplaced': len(rows) - placed,
            'y0': ys[0], 'y1': ys[-1],
            'amounts': [{'unit': 'lbs', 'amount': r2(sum(num(r['amount']) or 0 for r in lbs_rows)), 'rows': len(lbs_rows)}],
            'adjuvant_rows': len(rows) - len(lbs_rows),
            'note': 'Product lines; placed rows sit at the midpoint of the road stretch in the work order, so the location is approximate. Adjuvant and spreader lines carry no active ingredient and no amount. Waiting on the location-quality column before loading.',
            'files': 'data/incoming/2026-12/caltrans-d3/'})

    # ---- Caltrans District 11 work orders (no product or quantity columns)
    d11 = rd(os.path.join(INC, 'caltrans-d11', 'caltrans-d11-work-orders-2020-2026.csv'))
    by = defaultdict(list)
    for r in d11:
        by[r['county']].append(r)
    for c, rows in by.items():
        ys = sorted(int(r['year']) for r in rows if r['year'])
        placed = sum(1 for r in rows if r['lat'] and r['lon'])
        held(c, {
            'id': 'caltrans-d11', 'label': 'Caltrans District 11 chemical control work orders',
            'status': 'received, not loaded', 'rows': len(rows), 'placed': placed, 'unplaced': len(rows) - placed,
            'y0': ys[0], 'y1': ys[-1], 'amounts': [],
            'no_spray_rows': sum(1 for r in rows if r['no_spray_flag'] == 'Y'),
            'note': 'Work-order daily rows, not application amounts: the report has no product or quantity columns. They most likely describe the same District 11 use that CDPR PUR already reports by month.',
            'files': 'data/incoming/2026-12/caltrans-d11/'})

    # ---- staged CDPR PUR 2025
    p25 = json.load(open(os.path.join(INC, 'pur2025-statewide', 'normalize_summary.json'), encoding='utf-8'))
    for c, v in ({} if 'pur-2025' in LOADED_IN_DB else p25.get('counties', {})).items():
        held(c, {
            'id': 'pur-2025', 'label': 'CDPR Pesticide Use Reports 2025 (records request #26-1234)',
            'status': 'received, not loaded', 'rows': v['rows'], 'placed': v['with_section'],
            'unplaced': v['rows'] - v['with_section'], 'y0': 2025, 'y1': 2025,
            'amounts': [{'unit': 'lbs', 'amount': r2(float(v['lbs'])), 'rows': v['rows']}],
            'note': 'Staged statewide extract, not yet loaded into the database.',
            'files': 'data/incoming/2026-12/pur2025-statewide/'})
    skipped25 = p25.get('skipped_counties', {})

    # ---- operator naming coverage
    oc = json.load(open(os.path.join(ROOT, 'data', 'operator_coverage.json'), encoding='utf-8'))
    for c, v in oc.get('counties', {}).items():
        if c in counties:
            counties[c]['naming'] = {'apps': v['apps'], 'named': v['named'], 'pct': v['pct']}
            if v.get('region'):
                counties[c]['region'] = v['region']

    # ---- records requests: a request is listed for a county when the county name is one of
    # the slash-separated parts of its county field (parenthetical notes removed).
    rr = json.load(open(os.path.join(ROOT, 'data', 'records_requests.json'), encoding='utf-8'))
    for c in counties:
        counties[c]['requests'] = []
    statewide = []
    for q in rr.get('requests', []):
        field = q.get('county') or ''
        parts = [re.sub(r'\(.*?\)', '', p).strip() for p in field.split('/')]
        item = {'id': q['id'], 'agency': q['agency'], 'program': q['program'], 'status': q['status']}
        hit = False
        for c in counties:
            if c in parts or any(p.startswith(c + ',') for p in parts):
                counties[c]['requests'].append(item)
                hit = True
        if not hit and field.startswith('Statewide'):
            statewide.append(item)

    for c, v in counties.items():
        v['held_rows'] = sum(h['rows'] for h in v['held'] if not h['id'].startswith('sacramento-dot-2021'))
        reasons = {'no_location': 0, 'unmatched': 0, 'held': v['held_rows']}
        unmapped_amounts = []
        lbs = 0.0
        lbs_found = False
        for s in v['sources']:
            for k in ('no_location', 'unmatched'):
                reasons[k] += (s.get('unplaced_reasons') or {}).get(k, 0)
            for a in s.get('unmapped_amounts') or []:
                add_amount(unmapped_amounts, a['unit'], a['amount'], a['rows'])
                if a['unit'] == 'lbs':
                    lbs += a['amount']
                    lbs_found = True
        v['unplaced_reasons'] = reasons
        if unmapped_amounts:
            unmapped_amounts.sort(key=lambda a: -a['rows'])
            v['unmapped_amounts'] = unmapped_amounts
        if lbs_found:
            v['unmapped_lbs'] = r2(lbs)
        if c in skipped25:
            v['pur2025_note'] = 'PUR 2025 rows for this county were left out of the statewide extract because county data is used instead.'
        v['sources'].sort(key=lambda s: -s['rows'])
    out = {
        'generated': datetime.date.today().isoformat(),
        'about': ('County-level summary for the map\'s county layer. Per county: rows in the site database (2020-2026) '
                  'split into rows with a map point and rows without one, by source, with amounts in the unit each source '
                  'reports; records received but not loaded; operator-name coverage; and records requests that name the county. '
                  'Amounts are never converted between units. Built by build/gen_county_summary.py.'),
        'db_rows_total': sum(v['rows'] for v in counties.values()),
        'request_status_legend': rr.get('status_legend', {}),
        'statewide_requests': statewide,
        'counties': counties,
    }
    if DETAIL:
        for c, v in counties.items():
            if c in DETAIL.get('counties', {}):
                v['unplaced_detail'] = DETAIL['counties'][c]
                # The Madera county source is summed before rounding in the detail.
                # Use that same database sum so the source entry does not lose 0.01 lb
                # by rounding each location group first. This replaces the value; it adds nothing.
                for s in v['sources']:
                    if c == 'Madera' and s['id'] == 'cpra-madera-ag':
                        for d in v['unplaced_detail'].get('sources', []):
                            if d['id'] == s['id'] and d['total']['rows'] == s['rows'] and d['total']['lbs'] is not None:
                                for a in s['amounts']:
                                    if a['unit'] == 'lbs':
                                        a['amount'] = d['total']['lbs']
        if DETAIL.get('statewide'):
            out['unplaced_detail_statewide'] = DETAIL['statewide']
        out['unplaced_detail_note'] = (
            'unplaced_detail gives total, placed and unplaced rows with pounds of active ingredient where the '
            'row stores pounds (unit lbs and an amount), unplaced rows by reason and by use type, and the public '
            'operators named on unplaced rows. lbs is null when no row in that group stores pounds. '
            'lbs_unknown_rows counts rows with no stored pounds. Private operators are counted without names. '
            'Nothing is estimated.')
    return out



def _inside(poly, x, y):
    def ring(r):
        c = False
        for i in range(len(r)):
            x1, y1 = r[i]
            x2, y2 = r[i - 1]
            if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
                c = not c
        return c
    return ring(poly[0]) and not any(ring(h) for h in poly[1:])


def _segd(px, py, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = dx * dx + dy * dy
    t = 0 if L == 0 else max(0, min(1, ((px - a[0]) * dx + (py - a[1]) * dy) / L))
    return ((px - a[0] - t * dx) ** 2 + (py - a[1] - t * dy) ** 2) ** 0.5


def label_point(geo):
    """A point well inside the county (grid search for the point farthest from any edge), as [lat, lon]."""
    polys = [geo['coordinates']] if geo['type'] == 'Polygon' else geo['coordinates']
    best = None
    for poly in polys:
        xs = [q[0] for q in poly[0]]
        ys = [q[1] for q in poly[0]]
        n = 40
        for i in range(n + 1):
            for j in range(n + 1):
                x = min(xs) + (max(xs) - min(xs)) * i / n
                y = min(ys) + (max(ys) - min(ys)) * j / n
                if not _inside(poly, x, y):
                    continue
                d = min(_segd(x, y, ring[m], ring[m - 1]) for ring in poly for m in range(len(ring)))
                if best is None or d > best[0]:
                    best = (d, x, y)
    return [round(best[2], 3), round(best[1], 3)]


def write_boundaries(src):
    g = json.load(open(src, encoding='utf-8'))

    def rnd(x):
        if isinstance(x[0], (int, float)):
            return [round(x[0], 3), round(x[1], 3)]
        return [rnd(y) for y in x]

    def dedupe(ring):
        o = []
        for p in ring:
            if not o or o[-1] != p:
                o.append(p)
        if o[0] != o[-1]:
            o.append(o[0])
        return o

    feats = []
    for f in sorted(g['features'], key=lambda f: f['properties']['NAME']):
        geo = f['geometry']
        c = rnd(geo['coordinates'])
        if geo['type'] == 'Polygon':
            c = [dedupe(r) for r in c]
        else:
            c = [[dedupe(r) for r in poly] for poly in c]
        feats.append({'type': 'Feature',
                      'properties': {'county': f['properties']['NAME'].replace(' County', ''), 'geoid': f['properties']['GEOID']},
                      'geometry': {'type': geo['type'], 'coordinates': c}})
        feats[-1]['properties']['label'] = label_point(feats[-1]['geometry'])
    out = {'type': 'FeatureCollection',
           'source': 'U.S. Census Bureau TIGERweb, States and Counties, county boundaries for California (STATE=06), public domain. Simplified by the service (maxAllowableOffset 0.005 degrees) and rounded to 3 decimals. Each county carries a label point [lat, lon] inside it for the county layer.',
           'features': feats}
    with open(os.path.join(ROOT, 'data', 'boundaries', 'ca_counties.geojson'), 'w', encoding='utf-8') as fh:
        json.dump(out, fh, separators=(',', ':'))
        fh.write('\n')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--db-json')
    ap.add_argument('--boundaries', help='Census TIGERweb CA counties GeoJSON to simplify into data/boundaries/')
    a = ap.parse_args()
    if a.boundaries:
        write_boundaries(a.boundaries)
    out = build(load_db(a))
    with open(os.path.join(ROOT, 'data', 'county_summary.json'), 'w', encoding='utf-8') as fh:
        json.dump(out, fh, indent=1, ensure_ascii=False)
        fh.write('\n')
    print('counties', len(out['counties']), 'db rows', out['db_rows_total'])


if __name__ == '__main__':
    main()
