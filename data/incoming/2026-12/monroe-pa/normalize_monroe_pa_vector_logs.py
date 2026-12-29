#!/usr/bin/env python3
"""Monroe County (PA) Vector Control pesticide use logs, 2020-2026: one staged row per Control ID (distinct application).

Usage: python3 normalize_monroe_pa_vector_logs.py <folder with the three Pesticide Use Logs xlsx> [output csv]
Drops Site, Applicator Name, Applicator Cert. No., Field Comments and Application Time.
"""
import openpyxl, glob, collections, datetime, json, csv, re
import sys, os
SRC = sys.argv[1].rstrip('/') + '/'  # folder holding the three Pesticide Use Logs *.xlsx
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pa_monroe_vector_control_pesticide_use_logs.csv')
rows=[]
for f in sorted(glob.glob(SRC+'Pesticide*.xlsx')):
    ws=openpyxl.load_workbook(f, data_only=True)['data']
    rr=list(ws.iter_rows(values_only=True)); hdr=rr[0]
    for i,r in enumerate(rr[1:]):
        if any(c is not None for c in r):
            d=dict(zip(hdr,r)); d['_file']=f.split('/')[-1]; d['_row']=i+2; rows.append(d)
apps=collections.OrderedDict()
for d in rows:
    apps.setdefault(str(d['Control ID']), []).append(d)
def parse_amt(s):
    m=re.match(r'^([\d.,]+)\s*(.*)$', str(s or '').strip())
    return (float(m.group(1).replace(',','')), m.group(2).strip()) if m else (None, str(s or ''))
out=[]
for cid, v in apps.items():
    v=sorted(v, key=lambda d: d['_row'])
    d0=v[0]
    date=datetime.datetime.strptime(d0['Date of Application'], '%d-%b-%y').date()
    prods=[]
    for d in v:
        a,u=parse_amt(d['Amount Used'])
        prods.append({'product': re.sub(r'\s+', ' ', str(d['Product'] or '')).strip(), 'epa_reg_no': d['EPA #'], 'rate': d['Rate'], 'amount_used': d['Amount Used'], 'area_treated': d['Area Treated']})
    areas=set(str(d['Area Treated']) for d in v)
    acres=None
    if len(areas)==1:
        a,u=parse_amt(v[0]['Area Treated'])
        if u=='acre(s)': acres=a
    typ=d0['Type']
    out.append({
        'state_abbr':'PA','source_key':'pa_monroe_vector_control_pesticide_use_logs',
        'record_id': f'pa_monroe_vector_{cid}',
        'year': date.year, 'county': d0['County'],
        'operator': 'Monroe County (PA) Vector Control program',
        'activity': 'Mosquito control - ' + ('larvicide' if typ=='Larval' else 'adulticide' if typ=='Adult' else typ),
        'chemical': '; '.join(dict.fromkeys(p['product'] for p in prods)),
        'acres': acres,
        'lat': round(float(d0['Latitude']),6), 'lon': round(float(d0['Longitude']),6),
        'raw_props': {
            'control_id': cid, 'application_date': date.isoformat(), 'municipality': d0['Municipality'],
            'treatment_type': typ, 'product_rows': prods, 'product_row_count': len(prods),
            'area_treated_as_recorded': sorted(areas),
            'source_file': d0['_file'].replace(' ', '_'),
            'confidence': 'high',
        }})
out.sort(key=lambda r: (r['raw_props']['application_date'], r['record_id']))
cols=['state_abbr','source_key','record_id','year','county','operator','activity','chemical','acres','lat','lon','raw_props']
with open(OUT,'w',newline='') as f:
    w=csv.writer(f); w.writerow(cols)
    for r in out:
        w.writerow([r[c] if c!='raw_props' else json.dumps(r[c], ensure_ascii=False, sort_keys=True) for c in cols])
print('applications', len(out), 'product rows', len(rows))
print(collections.Counter(r['county'] for r in out))
print(collections.Counter(r['year'] for r in out))
print('with acres', sum(1 for r in out if r['acres'] is not None), 'acres sum', round(sum(r['acres'] or 0 for r in out),3))
print('types', collections.Counter(r['activity'] for r in out))
print('dates', out[0]['raw_props']['application_date'], out[-1]['raw_props']['application_date'])
