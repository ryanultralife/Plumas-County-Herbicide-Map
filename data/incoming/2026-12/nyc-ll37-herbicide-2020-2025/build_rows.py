#!/usr/bin/env python3
"""Build NYC Local Law 37 herbicide agency-by-product annual totals, 2020-2025."""
import csv, json, re
from pathlib import Path
from collections import defaultdict

ROOT = Path(__file__).resolve().parent
EXTRACT = ROOT / 'raw' / 'word_rows.json'
CSV2025 = ROOT / 'raw' / 'Appendix_2_2025_Agency_Product_Totals.csv'
SOURCE_KEY = 'nyc_ll37_herbicide_agency_product_annual'

AGENCY = {
    'APP2': 'NYC Parks',
    'DEP': 'NYC DEP',
    'DOT': 'NYC DOT',
    'NYCHA': 'NYCHA',
    'HPD': 'NYC HPD',
}

DILUTION = {
    2020: 'The 2020 report does not state the later diluted-versus-undiluted caveat. NYCHA tables note that, in some cases, liquid insecticide volume reflects dilution with one gallon of water. Quantities are kept as reported product gallons and pounds.',
    2021: 'The report says reporting of diluted versus undiluted amounts of applied pesticides can significantly affect reported amounts, and uniformity cannot be assured. Quantities are kept as reported product gallons and pounds.',
    2022: 'The report says reporting of diluted versus undiluted amounts of applied pesticides can significantly affect reported amounts, and uniformity cannot be assured. Quantities are kept as reported product gallons and pounds.',
    2023: 'The report says reporting of diluted versus undiluted amounts of applied pesticides can significantly affect reported amounts, and uniformity cannot be assured. Quantities are kept as reported product gallons and pounds.',
    2024: 'The report says reporting of diluted versus undiluted amounts of applied pesticides can significantly affect reported amounts, and uniformity cannot be assured. Quantities are kept as reported product gallons and pounds.',
    2025: 'The 2025 report says findings can be affected by decisions to report quantities of pesticide used by diluted versus undiluted amounts. Quantities are kept as reported product gallons and pounds.',
}

FERT_RULE = (
    'Flagged when the printed product name contains "fertilizer" and the row is in the report herbicide section. '
    'These are fertilizer-plus-herbicide products. Where the name states a herbicide concentration, it is below 1 percent '
    '(0.08 to 0.43 percent; one Andersons fertilizer also lists 1.0 percent Ronstar beside 0.125 percent Dimension). '
    'Products with a low percentage that do not say fertilizer are not flagged.'
)

def clean_name(epa, product):
    epa = (epa or '').strip()
    product = re.sub(r'\s+', ' ', product or '').strip()
    epa = re.sub(r'20\d\d\.$', '', epa)
    if product.startswith('CORNERSTONE PLUS'):
        product = 'CORNERSTONE PLUS'
    if product.startswith('DUPONT KRENITE S BRUSH CONTROL AGENT'):
        product = 'DUPONT KRENITE S BRUSH CONTROL AGENT'
    if product == 'FINALE HERBICIDE of':
        product = 'FINALE HERBICIDE'
    product = product.replace('Non- Crop', 'Non-Crop')
    product = product.replace('GOOSE/CRABGRAS S', 'GOOSE/CRABGRASS')
    product = product.replace('PRE- EMERGENCE', 'PRE-EMERGENCE')
    return epa, product

def fertilizer_flag(product):
    return 'fertilizer' in (product or '').lower()

rows_in = json.loads(EXTRACT.read_text())
out = []
seen_dot_2020_pathfinder = 0
for r in rows_in:
    if r['section'] != 'herbicide':
        continue
    if r['source'] not in AGENCY:
        continue
    if r['shifted']:
        continue
    if r['applications'] is None or r['gallons'] is None or r['pounds'] is None:
        continue
    epa, product = clean_name(r['epa'], r['product'])
    if r['year'] == 2020 and r['source'] == 'DOT' and epa == '62719-176' and product == 'PATHFINDER II' and r['gallons'] == 109.42:
        seen_dot_2020_pathfinder += 1
        if seen_dot_2020_pathfinder > 1:
            continue
    out.append({
        'year': r['year'],
        'agency': AGENCY[r['source']],
        'epa_reg': epa,
        'product': product,
        'gallons': r['gallons'],
        'pounds': r['pounds'],
        'applications': r['applications'],
        'active_ingredients': r.get('ai') or '',
        'source_table': {
            'APP2': 'Appendix 2, complete Parks product listing',
            'DEP': 'DEP pesticide products by pesticide type',
            'DOT': 'DOT pesticide products',
            'NYCHA': 'NYCHA pesticide products by pesticide type',
            'HPD': 'HPD pesticide products',
        }[r['source']],
        'pdf_page': r['page'],
        'epa_note': 'Printed EPA registration number is "+".' if epa == '+' else '',
    })

dot2023 = [
    ('DUPONT VIEWPOINT HERBICIDE', 2.83, 97.44, 465, 'Aminocyclopyrachlor; Imazapyr; Metsulfuron-methyl'),
    ('DERRINGER HERBICIDE', 98.61, 12.50, 464, 'Glufosinate-ammonium'),
    ('MILESTONE', 7.32, 0.00, 456, 'Aminopyralid, triisopropanolamine salt'),
    ('ESPLANADE 200 SC', 5.60, 0.00, 442, 'Indaziflam'),
    ('PATHFINDER II', 145.29, 1.13, 279, 'Triclopyr, butoxyethyl ester'),
    ('FINALE XL', 0.47, 0.00, 7, 'Glufosinate-ammonium'),
]
for product, gal, lb, apps, ai in dot2023:
    out.append({
        'year': 2023,
        'agency': 'NYC DOT',
        'epa_reg': '',
        'product': product,
        'gallons': gal,
        'pounds': lb,
        'applications': apps,
        'active_ingredients': ai,
        'source_table': 'DOT pesticide products',
        'pdf_page': 56,
        'epa_note': 'The printed 2023 DOT herbicide table omits EPA registration numbers.',
    })

def num(s):
    s = (s or '').replace(',', '').strip()
    return float(s) if s else 0.0

with CSV2025.open(encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        if not r['Pesticide type'].lower().startswith('herb'):
            continue
        agency = {'Parks': 'NYC Parks', 'DOT': 'NYC DOT', 'DEP': 'NYC DEP'}.get(r['Agency'], r['Agency'])
        out.append({
            'year': 2025,
            'agency': agency,
            'epa_reg': r['EPA reg. #'].strip(),
            'product': re.sub(r'\s+', ' ', r['EPA product name']).strip(),
            'gallons': num(r['Volume (gallons)']),
            'pounds': num(r['Weight (pounds)']),
            'applications': num(r['Total applications']),
            'active_ingredients': re.sub(r'\s+', ' ', r['Active ingredient data']).strip(),
            'source_table': 'Appendix 2, agency-by-product totals',
            'pdf_page': '',
            'epa_note': '',
        })

out.sort(key=lambda r: (r['year'], r['agency'], r['product'], r['epa_reg']))

staged = []
for i, r in enumerate(out, 1):
    flag = fertilizer_flag(r['product'])
    props = {
        'record_kind': 'unmapped_annual_total',
        'grain': 'agency_by_product_annual',
        'agency': r['agency'],
        'epa_reg': r['epa_reg'],
        'product': r['product'],
        'product_gallons': r['gallons'],
        'product_pounds': r['pounds'],
        'applications': r['applications'],
        'quantity_basis': 'reported product gallons and pounds, not active ingredient',
        'dilution_caveat': DILUTION[r['year']],
        'fertilizer_plus_herbicide_low_concentration': flag,
        'active_ingredients': r['active_ingredients'],
        'source_table': r['source_table'],
        'mapped': False,
    }
    if flag:
        props['fertilizer_flag_rule'] = FERT_RULE
    if r['pdf_page'] != '':
        props['pdf_page'] = r['pdf_page']
    if r['epa_note']:
        props['epa_note'] = r['epa_note']
    staged.append({
        'state_abbr': 'NY',
        'source_key': SOURCE_KEY,
        'record_id': f'{SOURCE_KEY}_{r["year"]}_{i:04d}',
        'year': r['year'],
        'county': 'New York City',
        'operator': r['agency'],
        'activity': 'Annual herbicide product total by agency and product',
        'chemical': r['product'],
        'helicopter': '',
        'acres': '',
        'lat': '',
        'lon': '',
        'raw_props': json.dumps(props, ensure_ascii=False, sort_keys=True),
    })

cols = ['state_abbr','source_key','record_id','year','county','operator','activity','chemical','helicopter','acres','lat','lon','raw_props']
with (ROOT / 'nyc-ll37-herbicide-agency-product-staged-rows.csv').open('w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=cols)
    w.writeheader()
    w.writerows(staged)

by = defaultdict(lambda: {'rows': 0, 'gallons': 0.0, 'pounds': 0.0, 'applications': 0.0, 'agencies': defaultdict(lambda: {'rows': 0, 'gallons': 0.0, 'pounds': 0.0, 'applications': 0.0}), 'fert_rows': 0})
for r in out:
    b = by[r['year']]
    b['rows'] += 1
    b['gallons'] += r['gallons']
    b['pounds'] += r['pounds']
    b['applications'] += r['applications']
    a = b['agencies'][r['agency']]
    a['rows'] += 1
    a['gallons'] += r['gallons']
    a['pounds'] += r['pounds']
    a['applications'] += r['applications']
    if fertilizer_flag(r['product']):
        b['fert_rows'] += 1

summary = {}
for y in sorted(by):
    b = by[y]
    summary[str(y)] = {
        'rows': b['rows'],
        'gallons': round(b['gallons'], 2),
        'pounds': round(b['pounds'], 2),
        'applications': b['applications'],
        'fertilizer_flag_rows': b['fert_rows'],
        'agencies': {k: {'rows': v['rows'], 'gallons': round(v['gallons'], 2), 'pounds': round(v['pounds'], 2), 'applications': v['applications']} for k, v in sorted(b['agencies'].items())},
    }
(ROOT / 'build_summary.json').write_text(json.dumps(summary, indent=2) + '\n')
print(json.dumps(summary, indent=2))
print('rows', len(staged))
