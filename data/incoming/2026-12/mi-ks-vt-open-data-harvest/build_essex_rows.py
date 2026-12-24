import csv, json, re
import os
HERE=os.path.dirname(os.path.abspath(__file__))
W=HERE+'/'
src=os.path.join(HERE, '..', 'essex-junction-vt', 'essex-junction-vt-2026-turf-tick.csv')
rows_in=list(csv.DictReader(open(src)))
def clean_site(site):
    # drop street addresses from site names; keep the facility description
    if '3 Baseball Fields' in site: return '3 Baseball Fields (city recreation site)'
    if 'Lower Football Field' in site: return 'Lower Football Field (city recreation site)'
    if site.startswith('Maple Street Park'): return site
    if 'woods/tall grass perimeter' in site: return 'City park site (10-15 ft woods/tall grass perimeter)'
    raise ValueError('unexpected site')
out=[]; clean=[]
for i,r in enumerate(rows_in,1):
    site=clean_site(r['site'])
    insec=r['active_ingredient'].strip()=='bifenthrin'
    kind='tick perimeter insecticide' if insec else 'turf herbicide/insecticide'
    c=dict(entry=i,year=r['year'],season=r['season'],site=site,contractor=r['contractor'],product_name=r['product_name'],epa_reg_no=r['epa_reg_no'],active_ingredient=r['active_ingredient'],application_rate=r['application_rate'],target_pest=r['target_pest'],application_method=r['application_method'])
    clean.append(c)
    out.append(dict(state_abbr='VT',source_key='vt_essex_junction_2026_parks_program',record_id=f'EJ2026_{i:02d}',year=2026,county='Essex Junction city',operator='City of Essex Junction (contractor: S&D Landscapes LLC)',activity=f"2026 Parks & Rec program entry ({r['season']}): {kind}, {r['application_method']} (seasonal program schedule; application date not recorded)",chemical=r['active_ingredient'],helicopter=None,acres=None,lat=44.490288,lon=-73.114121,raw_props=dict(site=site,season=r['season'],product_name=r['product_name'],epa_reg_no=r['epa_reg_no'],application_rate=r['application_rate'],target_pest=r['target_pest'],application_method=r['application_method'],record_type='program schedule entry (seasonal window, not a dated application)',confidence='low-medium (program sheet; no application dates or quantities)')))
with open(W+'essex_junction_vt_2026_parks_program_clean.csv','w',newline='') as fh:
    w=csv.DictWriter(fh,fieldnames=list(clean[0].keys())); w.writeheader(); w.writerows(clean)
print(len(out))
