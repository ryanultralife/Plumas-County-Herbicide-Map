import json, csv, re, collections
import os
HERE=os.path.dirname(os.path.abspath(__file__))
W=os.environ.get('WORK_DIR', HERE)+'/'  # expects vtrow/vt_row_parsed.json and 2023_Gaz_cousubs_national.txt
P=json.load(open(W+'vtrow/vt_row_parsed.json'))['permits']
gaz={}
for line in open(W+'2023_Gaz_cousubs_national.txt',encoding='latin-1'):
    f=line.rstrip('\n').split('\t')
    if f[0]=='VT': gaz[f[3].strip()]=(float(f[9]),float(f[10]))
STATE=(44.2601,-72.5754)
missing=set()
rows=[]
permits=[]
for p in P:
    pn=re.sub(r'\s+',' ',p['permit_no'] or 'ROW-2018-RR01 (from archive file name)').strip()
    chem='; '.join(p['active_ingredients']) if p['active_ingredients'] else 'Herbicide (active ingredients not recorded)'
    act=f"Right-of-Way Herbicide Permit ({p['kind']})"
    towns=[]; seen=set()
    for t in p['towns']:
        if t[0] not in seen: seen.add(t[0]); towns.append(t[0])
    permits.append(dict(idx=p['idx'],permit_no=pn,year=p['year'],permittee=p['permittee'],row_type=p['kind'],location_mode=p['mode'],towns='; '.join(towns),active_ingredients=chem,effective_date=p['effective'] or '',ocr=p['ocr'],source_url=p['url']))
    def add(town,latlon,loc):
        slug=re.sub(r'[^a-z0-9]+','_',town.lower()).strip('_')
        rows.append(dict(state_abbr='VT',source_key='vt_vaafm_row_herbicide_permits_2016_2025',record_id=f"{pn.replace(' ','_')}__{p['idx']:03d}_{slug}",year=p['year'],county=town,operator=p['permittee'],activity=act,chemical=chem,helicopter=None,acres=None,lat=latlon[0],lon=latlon[1],raw_props=dict(town=town,permit_no=pn,permittee=p['permittee'],permit_year=p['year'],row_type=p['kind'],location=loc,record_type='permit (authorised right-of-way herbicide use; not a dated application)',confidence='high (official permit)' if loc!='towns only in permit application attachment; placed at statewide point' else 'medium (permit towns not published; placed at statewide point)')))
    if p['mode']=='statewide':
        add('Statewide (VTrans Highways)',STATE,'statewide permit')
    elif p['mode']=='towns_in_application_attachment':
        add('Statewide (permit towns not published)',STATE,'towns only in permit application attachment; placed at statewide point')
    else:
        for t in towns:
            if t not in gaz: missing.add(t); continue
            add(t,gaz[t],'town centroid (Census 2023 gazetteer)')
print('missing',missing,'rows',len(rows),'permits',len(permits))
print(collections.Counter(r['raw_props']['location'] for r in rows))
print(collections.Counter(r['year'] for r in rows))
print(len(set(r['record_id'] for r in rows)))
json.dump(rows,open(W+'vt_vaafm_row_herbicide_permits_2016_2025.json','w'),ensure_ascii=False)
with open(W+'vt_vaafm_row_permits_2016_2025.csv','w',newline='') as fh:
    w=csv.DictWriter(fh,fieldnames=list(permits[0].keys())); w.writeheader(); w.writerows(sorted(permits,key=lambda x:x['idx']))
