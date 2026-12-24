#!/usr/bin/env python3
"""Normalize the City of Fort Collins, CO records release PRR-1033-2026.

Usage (from the repo root):
    python3 data/incoming/2026-12/normalize_fort_collins_co.py <raw release folder> [--out DIR]

Reads the transcription file fort-collins-co/fort-collins-co-transcription.txt (values copied as
written from the Streets spray log and the CDPS pesticide annual reports), checks the raw files
against the SHA-256 values in the transcription, cross-checks the transcribed product quantities
against the PDF text layers, and writes:
    fort-collins-co-file-inventory.csv
    fort-collins-co-streets-log.csv
    fort-collins-co-annual-report-areas.csv
    fort-collins-co-annual-report-products.csv
    fort-collins-co-catalogued-not-staged.csv
    fort-collins-co-staged-rows.csv   (rows as inserted into staging.state_records)
    normalize_summary.json
"""
import csv, hashlib, json, os, re, subprocess, sys, collections

HERE = os.path.dirname(os.path.abspath(__file__))
SRC_DIR = os.path.join(HERE, 'fort-collins-co')
TRANS = os.path.join(SRC_DIR, 'fort-collins-co-transcription.txt')
SOURCE_KEY = 'co_fort_collins_pesticide_records_prr_1033_2026'

args = sys.argv[1:]
if not args:
    sys.exit(__doc__)
raw_dir = args[0]
out = args[args.index('--out') + 1] if '--out' in args else SRC_DIR
os.makedirs(out, exist_ok=True)

def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()

files, log, pmas, prods, catalog = [], None, [], [], []
for line in open(TRANS, encoding='utf-8'):
    if not line.strip() or line.startswith('#'):
        continue
    f = [x.strip() for x in line.rstrip('\n').split(' | ')]
    k = f[0]
    if k == 'FILE':
        files.append(dict(zip(['file', 'role', 'pages', 'sha256'], f[1:])))
    elif k == 'LOG':
        log = dict(zip(['date', 'location', 'trade_name', 'active_ingredient', 'epa_reg_no', 'dilution_rate',
                        'applied_amount', 'area_treated', 'target', 'method', 'applicator'], f[1:]))
    elif k == 'PMA':
        pmas.append(dict(zip(['year', 'area_id', 'area_name', 'program', 'applicator_company', 'size', 'size_unit',
                              'start', 'end', 'target', 'source_file', 'page'], f[1:])))
    elif k == 'PROD':
        prods.append(dict(zip(['year', 'area_id', 'product', 'epa_reg_no', 'quantity', 'unit', 'method'], f[1:])))
    elif k == 'CATALOG':
        catalog.append(dict(zip(['year', 'item', 'detail'], f[1:])))

checks = {}
missing, mismatch = [], []
for fr in files:
    p = os.path.join(raw_dir, fr['file'])
    if not os.path.exists(p):
        missing.append(fr['file']); continue
    if sha(p) != fr['sha256']:
        mismatch.append(fr['file'])
checks['raw_files_listed'] = len(files)
checks['raw_files_missing'] = missing
checks['raw_files_sha_mismatch'] = mismatch

try:
    import openpyxl
    wb = openpyxl.load_workbook(os.path.join(raw_dir, 'Streets Pesticide Applicaiton Log.xlsx'))
    ws = wb.worksheets[0]
    rows = [r for r in ws.iter_rows(values_only=True) if any(v not in (None, '') for v in r)]
    data = rows[3]
    checks['streets_log_nonempty_rows'] = len(rows)
    checks['streets_log_matches_transcription'] = (
        str(data[0]).strip() == log['date'] and str(data[2]).strip() == log['trade_name']
        and str(data[4]).strip() == log['epa_reg_no'] and str(data[6]).strip() == log['applied_amount']
        and str(data[9]).strip() == log['method'])
except Exception as e:
    checks['streets_log_check'] = 'skipped: ' + type(e).__name__

texts = {}
def pdftext(fn):
    if fn not in texts:
        texts[fn] = subprocess.run(['pdftotext', '-layout', os.path.join(raw_dir, fn), '-'],
                                   capture_output=True, text=True).stdout
    return texts[fn]
pma_by = {(p['year'], p['area_id']): p for p in pmas}
found, notfound, skipped = 0, [], 0
for pr in prods:
    pm = pma_by[(pr['year'], pr['area_id'])]
    if pr['year'] == '2024' and pr['area_id'] == '4':
        skipped += 1; continue
    t = pdftext(pm['source_file'])
    q = pr['quantity']
    if pr['product'] in t and re.search(r'(?<![\d.])' + re.escape(q) + r'(?![\d])', t):
        found += 1
    else:
        notfound.append(f"{pr['year']} {pr['area_id']} {pr['product']} {q}")
checks['product_lines'] = len(prods)
checks['product_lines_found_in_text_layer'] = found
checks['product_lines_checked_from_page_image'] = skipped
checks['product_lines_not_found'] = notfound

sa = pdftext('City of Fort Collins Storm Water Pesticides Annual Report 2023 - 01112024.pdf')
checks['stormwater_2023_standalone_same_products'] = all(
    pr['product'] in sa for pr in prods if pr['year'] == '2023' and pr['area_id'] == '4'
    and not pr['product'].startswith('Total '))

def wcsv(name, rows, cols):
    with open(os.path.join(out, name), 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, fieldnames=cols); w.writeheader(); w.writerows(rows)

wcsv('fort-collins-co-file-inventory.csv', files, ['file', 'role', 'pages', 'sha256'])
wcsv('fort-collins-co-streets-log.csv', [log], list(log.keys()))
area_rows = []
for p in pmas:
    ps = [x for x in prods if (x['year'], x['area_id']) == (p['year'], p['area_id'])]
    area_rows.append(dict(p, product_lines=len(ps)))
wcsv('fort-collins-co-annual-report-areas.csv', area_rows, list(area_rows[0].keys()))
wcsv('fort-collins-co-annual-report-products.csv', prods, ['year', 'area_id', 'product', 'epa_reg_no', 'quantity', 'unit', 'method'])
wcsv('fort-collins-co-catalogued-not-staged.csv', catalog, ['year', 'item', 'detail'])

COLS = ['state_abbr', 'source_key', 'record_id', 'year', 'county', 'operator', 'activity', 'chemical',
        'helicopter', 'acres', 'lat', 'lon', 'raw_props']
staged = []
rp = {
    'record_type': 'application log entry',
    'date': '2026-07-02', 'date_as_written': log['date'],
    'location': log['location'],
    'loc_quality': 'facility and street name only (street number withheld); not geocoded',
    'product': log['trade_name'], 'active_ingredient_as_written': log['active_ingredient'],
    'epa_reg_no': log['epa_reg_no'], 'dilution_rate': log['dilution_rate'],
    'applied_amount_as_written': log['applied_amount'], 'area_treated_as_written': log['area_treated'],
    'target': log['target'], 'method': log['method'], 'applicator': log['applicator'],
    'acres_note': 'no acreage given; area treated is described as a management area type',
    'source_file': 'Streets Pesticide Applicaiton Log.xlsx',
    'confidence': 'high (single row read directly from the workbook)',
}
staged.append({'state_abbr': 'CO', 'source_key': SOURCE_KEY, 'record_id': 'fcco_streets_log_2026_01',
    'year': 2026, 'county': 'Larimer', 'operator': 'City of Fort Collins Streets Department',
    'activity': 'Streets Department spray log entry: ' + log['location'],
    'chemical': log['trade_name'], 'helicopter': 'false', 'acres': '', 'lat': '', 'lon': '',
    'raw_props': json.dumps(rp, sort_keys=True)})

for p in pmas:
    ps = [x for x in prods if (x['year'], x['area_id']) == (p['year'], p['area_id'])]
    pond = p['program'].startswith('park pond')
    if pond:
        loc = p['area_name']; lq = 'named park pond; not geocoded'
    elif p['program'].startswith('Natural Areas'):
        loc = 'City of Fort Collins Natural Areas (multiple locations near water)'; lq = 'program area, multiple locations; not geocoded'
    elif p['program'] == 'stormwater areas':
        loc = 'City of Fort Collins stormwater management areas'; lq = 'program area, citywide; not geocoded'
    else:
        loc = 'City of Fort Collins (citywide mosquito control program area)'; lq = 'program area, citywide; not geocoded'
    acres = p['size'].replace(',', '')
    note = 'acres = Size of Treatment Area on the annual report page'
    conf = 'high (annual totals read from the report form)'
    rp = {
        'record_type': 'annual report summary (CDPS annual report for discharges from the application of pesticides, permit COG860039)',
        'report_year': int(p['year']), 'area_id_as_printed': p['area_id'], 'area_name_as_printed': p['area_name'],
        'program': p['program'], 'applicator_company': p['applicator_company'],
        'treatment_area_size_as_written': p['size'] + ' ' + p['size_unit'],
        'period_start_as_written': p['start'], 'period_end_as_written': p['end'],
        'target': p['target'], 'location': loc, 'loc_quality': lq,
        'products': [{'product': x['product'], 'epa_reg_no': x['epa_reg_no'], 'quantity_as_written': x['quantity'],
                      'unit_as_written': x['unit'], 'method': x['method']} for x in ps],
        'source_file': p['source_file'], 'page': p['page'],
    }
    if p['year'] == '2022' and p['area_id'] in ('1', '2'):
        rp['label_note'] = ('2022 report: area name, applicator contact and treatment area size appear swapped between '
                            'area 1 and area 2; program assigned from the products and target text on the page')
        note += '; 2022 size may belong to the other area (labels appear swapped)'
        conf = 'medium (product and target values clear; area label and size appear swapped between areas 1 and 2)'
    if p['program'] == 'mosquito control':
        rp['pesticide_type'] = 'mosquito larvicide/adulticide products, not herbicides'
    rp['acres_note'] = note
    rp['confidence'] = conf
    staged.append({'state_abbr': 'CO', 'source_key': SOURCE_KEY,
        'record_id': f"fcco_ar{p['year']}_{p['area_id']}",
        'year': int(p['year']), 'county': 'Larimer',
        'operator': 'City of Fort Collins (' + p['program'] + ')',
        'activity': f"CDPS pesticide annual report {p['year']}, pest management area {p['area_id']}: {p['area_name']}",
        'chemical': '; '.join(x['product'] for x in ps), 'helicopter': 'false', 'acres': acres,
        'lat': '', 'lon': '', 'raw_props': json.dumps(rp, sort_keys=True)})

wcsv('fort-collins-co-staged-rows.csv', staged, COLS)

summary = {
    'source_key': SOURCE_KEY,
    'staged_rows': len(staged),
    'streets_log_rows': 1,
    'annual_report_area_rows': len(pmas),
    'rows_by_year': dict(sorted(collections.Counter(r['year'] for r in staged).items())),
    'rows_by_program': dict(collections.Counter(json.loads(r['raw_props']).get('program', 'Streets log') for r in staged)),
    'annual_report_acres_sum_as_written': round(sum(float(p['size'].replace(',', '')) for p in pmas), 2),
    'product_lines': len(prods),
    'geolocated_rows': 0,
    'checks': checks,
}
json.dump(summary, open(os.path.join(out, 'normalize_summary.json'), 'w'), indent=2)
print(json.dumps(summary, indent=2))
