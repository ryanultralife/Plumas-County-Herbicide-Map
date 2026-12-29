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
    'Flagged when the row is in the report herbicide section and either the printed product name contains "fertilizer", '
    'or the EPA registration label shows the product is fertilizer-based. '
    'Where a flagged name states a herbicide concentration, it is usually below 1 percent (0.08 to 0.43 percent); '
    'one Andersons fertilizer lists 1.0 percent Ronstar beside 0.125 percent Dimension. '
    'A low stated concentration alone is not enough to flag a product.'
)

AWARD_BASIS = (
    'EPA registration 53883-172-57131 is listed as EC Grow "Award 18-0-5 w .37 Prodiamine" '
    '(https://labelsds.com/view-product?product=6862). EC Grow describes AWARD Turf Fertilizer with Prodiamine '
    'and lists a 0.37 percent load (https://ecgrowproturf.com/index.php/product/prodiamine/). '
    'The same base registration, 53883-172, is the registration behind Choice Turf Premium Lawn Care Fertilizer with 0.37% Prodiamine.'
)
GREEN_BASIS = (
    'EPA registration 62719-486-534 is a supplemental registration of 62719-486, Dimension 0.1% FG. '
    'The EPA-accepted label for 62719-486 includes a guaranteed fertilizer analysis and says '
    'the turf herbicide and fertilizer components in this product are not effective until activated by rainfall or irrigation '
    '(https://www3.epa.gov/pesticides/chem_search/ppls/062719-00486-20241113.pdf).'
)
NAME_BASIS = 'The printed product name contains "fertilizer" and the row is in the report herbicide section.'
CLEARCAST_NOTE = (
    'Printed as 2,154.4 gallons and 116 applications. The same figure is printed in the 2022 citywide ten-most-frequent products table, '
    'the Parks ten-most-frequent table, and the Parks complete product listing, and it is included in the printed citywide herbicide total of 2,990 gallons. '
    'Other years of Parks Clearcast are 9.46 to 84.5 gallons. The 2022 report names imazamox among the active ingredients most frequently used, '
    'but it does not explain this volume. The printed figure is kept and flagged as an unexplained outlier.'
)
HELENA_NOTE = 'Thiophanate-methyl is printed on this row in the Parks herbicide listing, between other herbicide products. It is kept as printed.'
ALA_NOTE = 'Alachlor; Imazaquin is printed on this row in the 2025 Appendix 2 herbicide rows for DEP. It is kept as printed.'
TRUNC_NOTE = 'The report prints this product name cut off at the end of the name field. The printed text is kept.'
LABEL_FERTILIZER_EPA = {
    '53883-172-57131': AWARD_BASIS,
    '62719-486-534': GREEN_BASIS,
}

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
    product = product.replace('BRUSH-B- GON', 'BRUSH-B-GON')
    return epa, product

def fertilizer_flag(product, epa=''):
    return 'fertilizer' in (product or '').lower() or (epa or '') in LABEL_FERTILIZER_EPA

def clean_ai(ai):
    ai = ai or ''
    ai = ai.replace(' responsible for the technical FDNY manages Table 22 summarizes', '')
    ai = ai.replace(' ensures compliance City, provides a property records. by DCAS. pesticide products', '')
    ai = ai.replace(' ensures compliance city, provides a property records. by DCAS. pesticide products', '')
    ai = ai.replace('Glyphosate, 3 isopropylamine salt', 'Glyphosate, isopropylamine salt')
    ai = ai.replace('Dicamba, 3 dimethylamine salt', 'Dicamba, dimethylamine salt')
    ai = ai.replace('dimethylammoniu m', 'dimethylammonium')
    ai = ai.replace('Aminocyclopyrachl or', 'Aminocyclopyrachlor')
    ai = ai.replace('triisopropanolamin e', 'triisopropanolamine')
    ai = ai.replace('monoethanolamin e', 'monoethanolamine')
    ai = re.sub(r'- (?=[A-Za-z])', '-', ai)
    return re.sub(r'\s+', ' ', ai).strip()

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
    r['active_ingredients'] = clean_ai(r['active_ingredients'])
    flag = fertilizer_flag(r['product'], r['epa_reg'])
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
        props['fertilizer_flag_basis'] = LABEL_FERTILIZER_EPA.get(r['epa_reg'], NAME_BASIS)
    if r['year'] == 2022 and r['agency'] == 'NYC Parks' and r['product'].upper().startswith('CLEARCAST'):
        props['quantity_review'] = 'unexplained_outlier'
        props['quantity_review_note'] = CLEARCAST_NOTE
    if r['epa_reg'] == '87373-4-5905':
        props['ingredient_note'] = HELENA_NOTE
    if r['epa_reg'] == '241-329' and 'Alachlor' in r['active_ingredients']:
        props['ingredient_note'] = ALA_NOTE
    if r['product'].endswith(('HERBICI', 'ORNAMENTA', 'CRABGRASS P', 'CONTROL (')):
        props['product_name_note'] = TRUNC_NOTE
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
    if fertilizer_flag(r['product'], r['epa_reg']):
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
