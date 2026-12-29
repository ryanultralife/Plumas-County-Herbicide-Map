#!/usr/bin/env python3
import csv, io, json, re, collections, subprocess
from pathlib import Path

SRC = Path(__file__).resolve().parent / 'sources'
WT = Path(__file__).resolve().parents[4]
OUT = WT / 'data/incoming/2026-12/state-pesticide-figures'
OUT.mkdir(parents=True, exist_ok=True)
FIELDS = ['state','year','kind','geography','county','treatment_type','product_type','chemical','ingredient_as_reported','product_name','epa_registration','amount','unit','basis','value_status','include_in_chemical_total','source','note']
rows = []
recon = []

def add(**kw):
    rec = {k: '' for k in FIELDS}
    rec.update(kw)
    if rec['amount'] is None:
        rec['amount'] = ''
    rows.append(rec)

def chem_of(name):
    n = name.lower().replace('\u2010','-').replace('\u2011','-')
    if '2,4-db' in n or '2;4-db' in n or 'butyric' in n or 'butyrate' in n:
        return None
    if '2,4-dp' in n or '2;4-dp' in n or 'propionate' in n or 'propanoic' in n:
        return None
    if 'glyphosate' in n or 'phosphonomethyl' in n:
        return 'glyphosate'
    if n.strip() == 'd, choline salt':
        return '2,4-D'
    if 'atrazine' in n or 'aatrex' in n or 'acuron' in n:
        return 'atrazine'
    if 'simazine' in n or 'princep' in n:
        return 'simazine'
    if 'paraquat' in n or 'gramoxone' in n or 'cyclone' in n:
        return 'paraquat'
    if 'dicamba' in n or 'anisic' in n:
        return 'dicamba'
    if 'glufosinate' in n:
        return 'glufosinate'
    if 'triclop' in n or 'tripclopyr' in n:
        return 'triclopyr'
    if re.search(r'2,4-d\b', n) or '2;4-d' in n or 'dichlorophenoxy' in n:
        return '2,4-D'
    return None

HI_URL = {
 2020: 'https://dab.hawaii.gov/pi/files/2021/04/2020-RUP-Use-Report-revised-06152022.pdf',
 2021: 'https://dab.hawaii.gov/pi/files/2021/04/2021-RUP-Use-Report-revised-06012022.pdf',
 2022: 'https://dab.hawaii.gov/pi/files/2021/04/2022-RUP-Use-Report-revised-04262023.pdf',
 2023: 'https://dab.hawaii.gov/pi/files/2021/04/2023-RUP-Use-Report-updated.pdf',
 2024: 'https://dab.hawaii.gov/pi/files/2021/04/2024-RUP-Use-Report04072025.pdf',
 2025: 'https://dab.hawaii.gov/pi/files/2021/04/2025-RUP-Use-Report.pdf',
}
HI = [
 (2020, 'AATREX 4L', '100-497', 'Atrazine 42.6%', 'gal', 'product', {'Honolulu': (15.2, 47.75)}),
 (2020, 'ACURON', '100-1466', 'Atrazine 10.93% (mixture)', 'gal', 'product', {'Honolulu': (110.52, 185.1), 'Kauai': (247.25, 329.66)}),
 (2020, 'ATRAZINE 4L', '66222-36 / 34704-69', 'Atrazine 42.9% / 42.6%', 'gal', 'product', {'Honolulu': (10, 29.1), 'Kauai': (132.3, 715.24)}),
 (2020, 'CYCLONE SL 2.0', '100-1431', 'Paraquat dichloride 30.1%', 'gal', 'product', {'Hawaii': (0.75, 3.75)}),
 (2020, 'GRAMOXONE INTEON', '100-1217', 'Paraquat dichloride 30.1%', 'gal', 'product', {'Hawaii': (115, 785)}),
 (2020, 'GRAMOXONE SL 2.0', '100-1431', 'Paraquat dichloride 30.1%', 'gal', 'product', {'Hawaii': (737.93, 3482.64), 'Honolulu': (1145.56, 3280.82), 'Kauai': (66.61, 244.45), 'Maui': (345.38, 1525.38)}),
 (2021, 'AAtrex Nine-O', '100-585', 'Atrazine 88.2%', 'lb', 'product', {'Kauai': (98.30, 99.92)}),
 (2021, 'Acuron Herbicide', '100-1466', 'Atrazine 10.93% (mixture)', 'gal', 'product', {'Honolulu': (126.72, 202.35), 'Kauai': (181.65, 242.20)}),
 (2021, 'Atrazine 4L Herbicide', '34704-69', 'Atrazine 42.6%', 'gal', 'product', {'Kauai': (49.42, 395.33)}),
 (2021, 'Cyclone SL 2.0', '100-1431', 'Paraquat dichloride 30.1%', 'gal', 'product', {'Hawaii': (0.56, 2.25)}),
 (2021, 'Drexel Simazine 4L Herbicide', '19713-60', 'Simazine 42.1%', 'gal', 'product', {'Kauai': (2.50, 20.00)}),
 (2021, 'Gramoxone SL', '100-1217', 'Paraquat dichloride 30.1%', 'gal', 'product', {'Hawaii': (95.00, 397.00)}),
 (2021, 'Gramoxone SL 2.0', '100-1431', 'Paraquat dichloride 30.1%', 'gal', 'product', {'Hawaii': (715.17, 3119.75), 'Honolulu': (984.36, 2920.75), 'Kauai': (10.14, 40.53), 'Maui': (85.05, 440.40)}),
 (2021, 'Gramoxone SL 3.0', '100-1652', 'Paraquat dichloride 43.9%', 'gal', 'product', {'Hawaii': (75.63, 400.00)}),
 (2021, 'Princep 4L Herbicide', '100-526', 'Simazine 41.9%', 'gal', 'product', {'Hawaii': (0.24, 195.00)}),
 (2022, 'Acuron Herbicide', '100-1466', 'Atrazine 10.93% (mixture)', 'gal', 'product', {'Honolulu': (118.11, 191.18)}),
 (2022, 'Cyclone SL 2.0', '100-1431', 'Paraquat dichloride 30.1%', 'gal', 'product', {'Hawaii': (15.13, 81.50), 'Honolulu': (712.90, 2257.97), 'Kauai': (26.00, 60.83), 'Maui': (59.91, 291.14)}),
 (2022, 'Gramoxone SL', '100-1217', 'Paraquat dichloride 30.1%', 'gal', 'product', {'Hawaii': (95.00, 144.00), 'Honolulu': (32.70, 81.10), 'Maui': (1.38, 5.50)}),
 (2022, 'Gramoxone SL 3.0', '100-1652', 'Paraquat dichloride 43.9%', 'gal', 'product', {'Hawaii': (459.17, 2143.00)}),
 (2022, 'Princep 4L Herbicide', '100-526', 'Simazine 41.9%', 'gal', 'product', {'Hawaii': (1.64, 4.50)}),
 (2023, 'Gramoxone SL Herbicide', '100-1217', 'Paraquat dichloride 30.1%', 'lb', 'active ingredient', {'Hawaii': (40.00, 106.12)}),
 (2023, 'Gramoxone SL 2.0 Herbicide', '100-1431', 'Paraquat dichloride 30.1%', 'lb', 'active ingredient', {'Hawaii': (6.61, 5.50), 'Honolulu': (1083.27, 1667.67), 'Maui': (129.46, 205.40)}),
 (2023, 'Gramoxone SL 3.0 Herbicide', '100-1652', 'Paraquat dichloride 43.9%', 'lb', 'active ingredient', {'Hawaii': (218.40, 267.70), 'Kauai': (37.45, 79.00)}),
 (2024, 'Gramoxone SL Herbicide', '100-1217', 'Paraquat dichloride 30.1%', 'lb', 'active ingredient', {'Hawaii': (150.00, 53.00)}),
 (2024, 'Gramoxone SL 2.0 Herbicide', '100-1431', 'Paraquat dichloride 30.1%', 'lb', 'active ingredient', {'Hawaii': (13.00, 15.00), 'Honolulu': (1757.42, 2350.68), 'Maui': (98.00, 160.45)}),
 (2024, 'Gramoxone SL 3.0 Herbicide', '100-1652', 'Paraquat dichloride 43.9%', 'lb', 'active ingredient', {'Hawaii': (585.00, 608.90)}),
 (2025, 'Atrazine 4L Herbicide', '34704-69', 'Atrazine 42.6%', 'lb', 'active ingredient', {'Honolulu': (2.65, 1.34)}),
 (2025, 'Gramoxone SL 2.0 Herbicide', '100-1431', 'Paraquat Dichloride 30.1%', 'lb', 'active ingredient', {'Hawaii': (16.00, 16.00), 'Honolulu': (306.47, 508.89), 'Maui': (19.03, 40.11)}),
 (2025, 'Gramoxone SL 3.0 Herbicide', '100-1652', 'Paraquat Dichloride 43.9%', 'lb', 'active ingredient', {'Hawaii': (317.63, 323.50), 'Honolulu': (1786.64, 2793), 'Maui': (6.28, 205.73)}),
]
for year, product, epa, ing, unit, basis, counties in HI:
    mixture = 'mixture' in ing
    for county, (amt, acres) in counties.items():
        note = 'Area treated %s acres.' % acres
        if mixture:
            note += ' Acuron is a mixture. The product amount is not an atrazine amount and is not added to atrazine.'
        if year == 2020 and product == 'ATRAZINE 4L':
            note += ' The report lists two EPA registration numbers on this product row; the amounts are printed on the second registration line.'
        if product.startswith('Princep') and year == 2021:
            note += ' Printed as 0.24 gal on 195 acres.'
        if basis == 'product':
            note += ' Product quantity, not converted to active ingredient.'
        else:
            note += ' Reported as pounds of active ingredient.'
            if 'paraquat' in ing.lower():
                note += ' Paraquat is named as paraquat dichloride and is not converted to paraquat ion.'
        add(state='HI', year=year, kind='reported_use', geography='county', county=county,
            chemical=chem_of(product + ' ' + ing), ingredient_as_reported=ing,
            product_name=product, epa_registration=epa, amount=amt, unit=unit, basis=basis,
            value_status='reported', include_in_chemical_total='no' if mixture or basis == 'product' else 'yes',
            source=HI_URL[year], note=note)

MN_SRC = 'https://www2.mda.state.mn.us/webapp/lis/chemsold_default.jsp'
txt = (SRC / 'mn_detail_all.txt').read_text(encoding='ascii')
txt = txt[txt.find('"YEAR"'):]
detail = [r for r in csv.reader(io.StringIO(txt)) if len(r) == 4][1:]
mn_sum = collections.defaultdict(float)
for year, ptype, chem, pounds in detail:
    chem_n = chem.strip()
    group = chem_of(chem_n)
    amt = float(pounds)
    status = 'reported'
    note = 'Pounds of active ingredient in products reported sold in Minnesota.'
    include = 'yes'
    if amt == 0:
        status = 'less_than_0.01_lb'
        include = 'no'
        note += ' A printed 0.00 means sales less than one hundredth of a pound, not a confirmed zero.'
    if 'SALT' in chem_n or 'ESTER' in chem_n or 'ISOOCTYL' in chem_n:
        note += ' Salt or ester form kept separate and not converted to the parent acid.'
    if chem_n == 'GLUFOSINATE-P-AMMONIUM':
        note += ' Glufosinate-P-ammonium is listed separately from glufosinate-ammonium and is not added to it.'
    add(state='MN', year=int(year), kind='sales', geography='statewide', product_type=ptype.strip(),
        chemical=group, ingredient_as_reported=chem_n, amount=amt, unit='lb', basis='active ingredient',
        value_status=status, include_in_chemical_total=include, source=MN_SRC, note=note)
    mn_sum[(int(year), chem_n)] += amt

res = (SRC / 'mn_res.html').read_text(errors='replace')
res_txt = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', res))
summary = {}
for m in re.finditer(r'(20\d\d) ([A-Z0-9 ,:\-\(\)]+?) ([\d]+\.\d\d)', res_txt):
    summary[(int(m.group(1)), m.group(2).strip())] = float(m.group(3))
mn_mismatch = []
for key, val in sorted(mn_sum.items()):
    printed = summary.get(key)
    ok = printed is not None and abs(printed - val) <= 0.02
    if not ok:
        mn_mismatch.append((key, round(val, 2), printed))
    recon.append(['MN', key[0], 'sales', key[1], round(val, 2), '' if printed is None else printed, 'product-type rows summed vs summary by chemical', 'match' if ok else 'check'])
print('MN mismatches', mn_mismatch, 'summary keys', len(summary), 'detail keys', len(mn_sum))

NJ_SRC = 'https://dep.nj.gov/wp-content/uploads/pesticides/bpo/pem/surveys/priv2021.pdf'
nj = (SRC / 'nj2021.txt').read_text(errors='replace')
nj_vals = [
 ('2,4-D', 23644, '2,4-D'),
 ('Atrazine', 47356, 'atrazine'),
 ('Dicamba', 5885, 'dicamba'),
 ('Glufosinate-ammonium', 9948, 'glufosinate'),
 ('Glyphosate', 167674, 'glyphosate'),
 ('Gramoxone*', 3799, 'paraquat'),
 ('Simazine', 6439, 'simazine'),
 ('Tripclopyr', 252, 'triclopyr'),
 ('Paraquat', 7108, 'paraquat'),
]
for name, val, group in nj_vals:
    printed = f'{val:,}'
    if printed not in nj:
        print('NJ missing', name, printed)
    note = 'Private applicator agricultural survey, statewide, pounds of active ingredient. Response rate 73 percent.'
    include = 'yes'
    if name == 'Gramoxone*':
        note += ' Gramoxone is printed as its own row, separate from paraquat. The asterisk means the compound was not reported in the 2018 survey. Not added to paraquat.'
        include = 'no'
    if name == 'Tripclopyr':
        note += ' Printed as Tripclopyr.'
    add(state='NJ', year=2021, kind='survey', geography='statewide', chemical=group,
        ingredient_as_reported=name, amount=val, unit='lb', basis='active ingredient',
        value_status='reported', include_in_chemical_total=include, source=NJ_SRC, note=note)
recon.append(['NJ', 2021, 'survey', 'all pesticides', '', 1007251, 'printed statewide total', 'context only'])
recon.append(['NJ', 2021, 'survey', 'herbicides', '', 469157, 'printed herbicide total', 'context only'])

NY = SRC / 'ny'
UNASSIGNED = {'UNREPORTED COUNTY', 'INVALID COUNTY', 'IRREGULAR COUNTY'}

def load_ny(kind_file):
    data = []
    for year in (2020, 2021, 2022):
        for line in (NY / ('y%d' % year) / (kind_file + '_cnty.tab')).read_text(encoding='latin1').splitlines():
            p = line.split('\t')
            if len(p) < 4:
                continue
            name = p[2].strip()
            group = chem_of(name)
            if not group:
                continue
            data.append((year, p[0].strip(), name, float(p[3]), group))
    return data

def statewide_ny(kind_file):
    out = {}
    for year in (2020, 2021, 2022):
        for line in (NY / ('y%d' % year) / (kind_file + '_all.tab')).read_text(encoding='latin1').splitlines():
            p = line.split('\t')
            if len(p) < 3:
                continue
            name = p[1].strip()
            if chem_of(name):
                out[(year, name)] = float(p[2])
    return out

for kind_file, kind, label in (
    ('ai_sales', 'sales', 'Sales to private applicators'),
    ('ai_use', 'reported_use', 'Commercial applicator applications'),
):
    county_rows = load_ny(kind_file)
    state_tot = statewide_ny(kind_file)
    sums = collections.defaultdict(float)
    for year, county, name, amt, group in county_rows:
        sums[(year, name)] += amt
        unassigned = county.upper() in UNASSIGNED
        suspect = (kind == 'reported_use' and year == 2022 and county.upper() == 'MONROE' and name.upper() == 'BUTOXYETHYL 2,4-DICHLOROPHENOXYACETATE')
        note = label + ', pounds of active ingredient.'
        if name.lower() not in (group.lower(),):
            note += ' Named form kept separate and not converted to acid equivalent.'
        if unassigned:
            note += ' County is printed as unreported, invalid, or irregular. Kept unassigned, not placed in a county.'
        status = 'reported'
        include = 'yes'
        if suspect:
            status = 'suspect'
            include = 'no'
            note += ' Monroe County is 96,206 of 104,364 pounds of this ester in 2022, against 305 pounds in 2020 and 555 pounds in 2021. Kept out of totals.'
        add(state='NY', year=year, kind=kind, geography='unassigned' if unassigned else 'county',
            county=county, chemical=group, ingredient_as_reported=name, amount=round(amt, 6),
            unit='lb', basis='active ingredient', value_status=status, include_in_chemical_total=include,
            source='https://psur.cce.cornell.edu/Resources/downloads/%d/allreports-%d.zip' % (year, year), note=note)
    for key, printed in sorted(state_tot.items()):
        got = sums.get(key, 0.0)
        ok = abs(got - printed) <= 0.05
        recon.append(['NY', key[0], kind, key[1], round(got, 4), round(printed, 4), 'county rows summed vs statewide file', 'match' if ok else 'check'])
        if not ok:
            print('NY mismatch', kind, key, got, printed)

top = [
 (2023, 'sales', 'Glyphosate', 681048, 'glyphosate'),
 (2023, 'sales', 'Isopropylamine salt of glyphosate', 512828, 'glyphosate'),
 (2023, 'sales', 'Atrazine', 479206, 'atrazine'),
 (2023, 'reported_use', 'Glyphosate', 448041, 'glyphosate'),
 (2023, 'reported_use', 'Atrazine', 377162, 'atrazine'),
 (2023, 'reported_use', 'Isopropylamine salt of glyphosate', 278943, 'glyphosate'),
 (2024, 'sales', 'Glyphosate', 716396, 'glyphosate'),
 (2024, 'sales', 'Isopropylamine salt of glyphosate', 537147, 'glyphosate'),
 (2024, 'sales', 'Atrazine', 448406, 'atrazine'),
 (2024, 'reported_use', 'Glyphosate', 521794, 'glyphosate'),
 (2024, 'reported_use', 'Atrazine', 394427, 'atrazine'),
 (2024, 'reported_use', 'Isopropylamine salt of glyphosate', 247294, 'glyphosate'),
]
for year, kind, name, amt, group in top:
    url = 'https://dec.ny.gov/sites/default/files/2024-12/prl2023.pdf' if year == 2023 else 'https://dec.ny.gov/sites/default/files/2026-03/prl2024.pdf'
    who = 'Sold by commercial permit holders to private applicators' if kind == 'sales' else 'Applied by certified commercial applicators and technicians'
    add(state='NY', year=year, kind=kind, geography='statewide', chemical=group,
        ingredient_as_reported=name, amount=amt, unit='lb', basis='active ingredient',
        value_status='reported', include_in_chemical_total='yes', source=url,
        note=who + '. Statewide top-ten list only. County figures by ingredient for this year were not available. Absence from the top ten is not zero. Salt form kept separate.')

VT_STATE = 'https://agriculture.vermont.gov/public-health-agricultural-resource-management-division/pesticide-programs/pesticide-usage-reported'
vt_rows = json.load(open(SRC / 'vt_target_rows.json'))
vt_state = {}
for year in range(2020, 2025):
    text = subprocess.check_output(['pdftotext', '-layout', str(SRC / ('vt/vt%d_state.pdf' % year)), '-'], text=True)
    for line in text.splitlines():
        m = re.match(r'\s*(.+?)\s{2,}([\d,.]+)\s*$', line)
        if not m:
            continue
        name = re.sub(r'\s+', ' ', m.group(1)).strip()
        if name.lower() == '2,4-dp':
            continue
        group = chem_of(name)
        if name.lower() == 'diglycolamine salt':
            group = 'dicamba'
        if not group:
            continue
        vt_state[(year, name)] = float(m.group(2).replace(',', ''))

def vt_group(ing):
    if 'dicamba' in ing.lower() or 'anisic' in ing.lower() or ing.lower() == 'diglycolamine salt':
        return 'dicamba'
    return chem_of(ing)

county_sum = collections.defaultdict(float)
for o in vt_rows:
    year = o['year']
    ing = o['ingredient']
    mismatch = year == 2021 and ing in ('2,4-D', 'Glyphosate', 'Triclopyr')
    for county, val in o['values'].items():
        if county == 'Grand Total':
            continue
        county_sum[(year, ing.lower())] += val
        note = 'Reported use by certified commercial, non-commercial, and government applicators. Pounds of active ingredient.'
        if county == '_Not Specified':
            note += ' County not specified.'
        if ing.lower() not in ('2,4-d', 'atrazine', 'glyphosate', 'paraquat', 'simazine', 'triclopyr', 'dicamba', 'glufosinate ammonium'):
            note += ' Named form kept separate and not converted.'
        status = 'reported'
        include = 'yes'
        if mismatch:
            status = 'does_not_match_later_statewide_revision'
            include = 'no'
            note += ' The 2021 county report does not match the later revised statewide list for this ingredient. Kept out of totals.'
        add(state='VT', year=year, kind='reported_use', geography='county', county=county,
            treatment_type=o['treatment'] or '', chemical=vt_group(ing), ingredient_as_reported=ing,
            amount=val, unit='lb', basis='active ingredient', value_status=status,
            include_in_chemical_total=include, source=VT_STATE, note=note)

for (year, name), printed in sorted(vt_state.items()):
    got = county_sum.get((year, name.lower()), 0.0)
    diff = got - printed
    status = 'match' if abs(diff) <= 0.15 else 'county report differs from later statewide revision'
    recon.append(['VT', year, 'reported_use', name, round(got, 4), printed, 'county rows summed vs statewide active-ingredient list', status])
    note = 'Statewide list, revised reporting. Excludes biocide and disinfectant active ingredients.'
    if name.lower() not in ('2,4-d', 'atrazine', 'glyphosate', 'paraquat', 'simazine', 'triclopyr', 'dicamba', 'glufosinate ammonium'):
        note += ' Named form kept separate and not converted.'
    add(state='VT', year=year, kind='reported_use', geography='statewide', chemical=vt_group(name),
        ingredient_as_reported=name, amount=printed, unit='lb', basis='active ingredient',
        value_status='reported', include_in_chemical_total='yes', source=VT_STATE, note=note)

MD_FILES = {
 2020: SRC / 'md/2020-MD-Pest-FINAL-PUB.txt',
 2022: SRC / 'md/2022-MD-Pesticide.txt',
 2024: SRC / 'md/2024-MD-Pesticide_Pub_Final.txt',
}
MD_URL = {
 2020: 'https://www.nass.usda.gov/sites/default/files/Statistics_by_State/Maryland/Publications/Pesticide/2020-MD-Pest-FINAL-PUB.pdf',
 2022: 'https://www.nass.usda.gov/sites/default/files/Statistics_by_State/Maryland/Publications/Pesticide/2022-MD-Pesticide.pdf',
 2024: 'https://www.nass.usda.gov/sites/default/files/Statistics_by_State/Maryland/Publications/Pesticide/2024-MD-Pesticide_Pub_Final.pdf',
}

def md_group(name):
    n = name.lower()
    if '2;4-db' in n or '2;4-dp' in n:
        return None
    if 'triclop' in n or 'triclo' in n:
        return 'triclopyr'
    return chem_of(name.replace(';', ','))

for year, path in MD_FILES.items():
    lines = path.read_text(errors='replace').splitlines()
    pub = {}
    nopub = set()
    mode = None
    for line in lines:
        if re.search(r'PUBLISHABLE ESTIMATES - ALPHABETICAL|Publishable Estimates - Alphabetical', line, re.I):
            mode = 'pub'
            continue
        if re.search(r'Not Publishable|NOT PUBLISHABLE', line, re.I):
            mode = 'nopub'
            continue
        if mode and re.search(r'Top 10|TOP 10|TOP 20', line):
            mode = None
        if mode == 'pub':
            for m in re.finditer(r'([A-Za-z][A-Za-z0-9 ;,\-\.\(\)]*?)\s{2,}([\d,]+)', line):
                name = re.sub(r'\s+', ' ', m.group(1)).strip()
                name = re.sub(r'^\d+\s+', '', name)
                if md_group(name):
                    pub[name] = int(m.group(2).replace(',', ''))
        if mode == 'nopub':
            name = re.sub(r'\s+', ' ', line).strip()
            name = re.sub(r'\s+[FHIO]$', '', name).strip()
            if md_group(name) and not re.search(r'\d', name):
                nopub.add(name)
    for name, val in sorted(pub.items()):
        note = 'Survey estimate, pounds of active ingredient. Combined use of farm operators, certified private applicators, commercial businesses, and public agencies.'
        if name.lower().startswith('all '):
            note += ' Source grouping, kept as printed.'
        elif 'salt' in name.lower() or 'triclop' in name.lower():
            note += ' Salt or ester form kept separate and not converted.'
        add(state='MD', year=year, kind='survey', geography='statewide', chemical=md_group(name),
            ingredient_as_reported=name, amount=val, unit='lb', basis='active ingredient',
            value_status='publishable_estimate', include_in_chemical_total='yes',
            source=MD_URL[year], note=note)
    for name in sorted(nopub):
        add(state='MD', year=year, kind='survey', geography='statewide', chemical=md_group(name),
            ingredient_as_reported=name, amount=None, unit='lb', basis='active ingredient',
            value_status='not_publishable', include_in_chemical_total='no', source=MD_URL[year],
            note='Listed as reported but not publishable, due to disclosure or less than 1 pound reported. Missing, not zero. A letter beside the name is the pesticide type, not a suppression code.')
    print('MD statewide', year, 'pub', sorted(pub), 'nopub', sorted(nopub))

for year, path in MD_FILES.items():
    lines = path.read_text(errors='replace').splitlines()
    in_county = False
    county = None
    caroline_block = 0
    for line in lines:
        if re.search(r'by County in', line, re.I):
            in_county = True
            continue
        if in_county and re.search(r'by Season|BY SEASON', line, re.I):
            in_county = False
            continue
        if not in_county:
            continue
        mcounty = re.match(r"^(ALLEGANY|ANNE ARUNDEL|BALTIMORE|CALVERT|CAROLINE|CARROLL|CECIL|CHARLES|DORCHESTER|FREDERICK|GARRETT|HARFORD|HOWARD|KENT|MONTGOMERY|PRINCE GEORGE'S|QUEEN ANNE'S|SOMERSET|ST\. MARY'S|TALBOT|WASHINGTON|WICOMICO|WORCESTER)\b", line)
        if mcounty and not re.search(r'County|Pesticide|Pounds|Active', mcounty.group(1)):
            newc = mcounty.group(1).strip().replace('\u2019', "'")
            if newc == 'CAROLINE' and year == 2020:
                caroline_block += 1
            county = newc
        m = re.search(r'(.+?)\s+([FHIO])\s+([\d,]+)\s*$', line)
        if not m or not county:
            continue
        name = re.sub(r'\s+', ' ', m.group(1)).strip()
        if name.upper().startswith(county.upper()):
            name = name[len(county):].strip()
        group = md_group(name)
        if not group:
            continue
        amt = int(m.group(3).replace(',', ''))
        status = 'publishable_estimate'
        include = 'yes'
        note = 'Top 10 publishable pesticides in this county only. A chemical missing from a county list is not zero.'
        if year == 2024:
            note += ' Some continuation headings in the 2024 publication say 2022; the values differ from the 2022 publication and are treated as 2024.'
        if year == 2020 and county == 'CAROLINE' and caroline_block >= 2:
            status = 'suspect_county_label'
            include = 'no'
            note += ' This second block is printed CAROLINE, but Carroll County is missing from the alphabetical county sequence and this block sits where Carroll would fall. Kept as printed and out of totals.'
        add(state='MD', year=year, kind='survey', geography='county', county=county,
            chemical=group, ingredient_as_reported=name, amount=amt, unit='lb',
            basis='active ingredient', value_status=status, include_in_chemical_total=include,
            source=MD_URL[year], note=note)

with (OUT / 'state_pesticide_figures.csv').open('w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=FIELDS)
    w.writeheader()
    w.writerows(rows)
with (OUT / 'reconciliation.csv').open('w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['state','year','kind','ingredient','sum_of_parts','printed_total','comparison','status'])
    w.writerows(recon)
public = [{k: r[k] for k in FIELDS if r[k] != ''} for r in rows]
payload = {
 'title': 'State-published pesticide figures for eight herbicides',
 'chemicals': ['atrazine','glyphosate','2,4-D','paraquat','dicamba','glufosinate','triclopyr','simazine'],
 'kinds': ['sales','reported_use','survey'],
 'note': 'These figures are sales, reported use, or survey estimates published by states. They are not spray totals and are not included in application totals. Salt and ester forms are kept as reported. A missing or not-publishable value is not zero.',
 'rows': public,
}
(WT / 'data/state_pesticide_figures.json').write_text(json.dumps(payload, separators=(',', ':')) + '\n')
counts = collections.Counter((r['state'], r['kind'], r['geography']) for r in rows)
print('rows', len(rows))
for k, v in sorted(counts.items()):
    print(k, v)
print('recon', len(recon), collections.Counter(r[-1] for r in recon))
missing_chem = [r for r in rows if not r['chemical']]
print('missing chemical', len(missing_chem))
