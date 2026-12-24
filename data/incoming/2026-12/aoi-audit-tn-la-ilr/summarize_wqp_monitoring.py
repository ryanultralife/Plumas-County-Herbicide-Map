import csv,collections,json
csv.field_size_limit(10**9)
HERB = ["glyc","atraz","2,4-d","simaz","metol","diur","tricl","prometon","dicamba","imazapyr","aminopyralid","clopyralid","acetochlor","alachlor","pendimethalin","hexazinone","tebuthiuron","bromacil","bentazon","mcpa","picloram","fluridone","endothal","endothall","diquat","cyanazine","metribuzin","propazine","oryzalin","norflurazon","sulfometuron","imazapic","imazethapyr","oxyfluorfen","benefin","ethalfluralin","butylate","molinate","thiobencarb","propanil","linuron","terbacil","bromoxynil","tribenuron","nicosulfuron","fluometuron","prometryn","ametryn","terbutryn","napropamide","pronamide","propyzamide","dichlobenil","bensulide","dacthal","chlorthal","metsulfuron","sulfosulfuron","rimsulfuron","flumetsulam","cloransulam","isoxaflutole","mesotrione","topramezone","tembotrione","fomesafen","lactofen","acifluorfen","flumioxazin","carfentrazone","sulfentrazone","pyroxasulfone","saflufenacil","indaziflam","aminocyclopyrachlor","fluroxypyr","clethodim","sethoxydim"]
def is_herb(n):
    n=(n or '').lower()
    return 'phenol' not in n and any(h in n for h in HERB)
def det(r):
    if (r.get('ResultDetectionConditionText') or '').strip(): return False
    try: return float((r.get('ResultMeasureValue') or '').strip())>0
    except ValueError: return False
stations={}
for s in ['TN','AL','AR','OK','CA']:
    for r in csv.DictReader(open(f'st_{s}/station.csv',encoding='utf-8-sig',errors='ignore')):
        stations[r['MonitoringLocationIdentifier']]=r
out={}
def summarize(label, rows):
    by=collections.defaultdict(list)
    for r in rows: by[r['OrganizationIdentifier']].append(r)
    res={}
    for o,rs in sorted(by.items(), key=lambda kv:-len(kv[1])):
        w=[r for r in rs if r['ActivityMediaName']=='Water']
        hw=[r for r in w if is_herb(r['CharacteristicName'])]
        yrs=sorted(r['ActivityStartDate'][:4] for r in rs)
        hy=sorted(r['ActivityStartDate'][:4] for r in hw)
        res[o]={'org_name':rs[0]['OrganizationFormalName'],'pesticide_results_all_media':len(rs),'sites_all_media':len({r['MonitoringLocationIdentifier'] for r in rs}),
          'media':dict(collections.Counter(r['ActivityMediaName'] for r in rs)),'years':[yrs[0],yrs[-1]],
          'water_results':len(w),'herbicide_water_results':len(hw),'herbicide_water_sites':len({r['MonitoringLocationIdentifier'] for r in hw}),
          'herbicide_water_years':[hy[0],hy[-1]] if hy else None,'herbicide_analytes':len({r['CharacteristicName'] for r in hw}),
          'top_herbicide_analytes':collections.Counter(r['CharacteristicName'] for r in hw).most_common(8),
          'herbicide_detections_numeric_gt0':sum(1 for r in hw if det(r)),
          'herbicide_by_year':dict(sorted(collections.Counter(r['ActivityStartDate'][:4] for r in hw).items()))}
    out[label]=res
    print('=====',label)
    for o,v in res.items(): print(' ',o,'| pest',v['pesticide_results_all_media'],'sites',v['sites_all_media'],v['years'],'| water',v['water_results'],'| herb',v['herbicide_water_results'],'hsites',v['herbicide_water_sites'],v['herbicide_water_years'],'| det',v['herbicide_detections_numeric_gt0'],'|',v['top_herbicide_analytes'][:5])
def load(s):
    return list(csv.DictReader(open(f'wqp_{s}/result.csv',encoding='utf-8-sig',errors='ignore')))
def huc(r):
    st=stations.get(r['MonitoringLocationIdentifier']); return (st or {}).get('HUCEightDigitCode','') or ''
tnr=[]
for s in ['TN','AL']:
    tnr+= [r for r in load(s) if huc(r).startswith(('0601','0602','0603'))]
summarize('Tennessee River basin HUC 0601-0603 (sites in TN and AL)', tnr)
ilr=[]
for s in ['AR','OK']:
    ilr+=[r for r in load(s) if huc(r)=='11110103']
summarize('Illinois River HUC 11110103 (sites in AR and OK)', ilr)
la=[]
for r in load('CA'):
    st=stations.get(r['MonitoringLocationIdentifier'])
    if st and st.get('CountyCode')=='037': la.append(r)
summarize('Los Angeles County (county code 037)', la)
# missing station joins
for s in ['TN','AL','AR','OK','CA']:
    rs=load(s); miss=sum(1 for r in rs if r['MonitoringLocationIdentifier'] not in stations)
    nohuc=sum(1 for r in rs if r['MonitoringLocationIdentifier'] in stations and not huc(r))
    print(s,'rows',len(rs),'no station record',miss,'station w/o HUC',nohuc)
json.dump(out,open('wqp_summary.json','w'),indent=1)

# ---- surface-water split
SW_TYPES={'Stream','River/Stream','River/Stream Perennial','River/Stream Intermittent','River/Stream Ephemeral','Lake','Reservoir','Lake, Reservoir, Impoundment','Estuary','Wetland','Riverine Impoundment','Pond','Stream: Canal','Canal Drainage','Facility Other','Stream: Ditch','Ocean','Coastal','River/stream','Great Lake','Channelized Stream'}
def sw(r):
    t=stations[r['MonitoringLocationIdentifier']].get('MonitoringLocationTypeName','')
    return not any(k in t.lower() for k in ['well','spring','subsurface','borehole'])
detail={}
def split(label, rows):
    hw=[r for r in rows if r['ActivityMediaName']=='Water' and is_herb(r['CharacteristicName'])]
    s=[r for r in hw if sw(r)]; g=[r for r in hw if not sw(r)]
    types=collections.Counter(stations[r['MonitoringLocationIdentifier']].get('MonitoringLocationTypeName') for r in hw)
    byorg={}
    for r in s:
        o=r['OrganizationIdentifier']; d=byorg.setdefault(o,{'results':0,'sites':set(),'years':[] ,'det':0})
        d['results']+=1; d['sites'].add(r['MonitoringLocationIdentifier']); d['years'].append(r['ActivityStartDate'][:4]); d['det']+=det(r)
    print('#####',label,'herb water',len(hw),'surface',len(s),'sites',len({r['MonitoringLocationIdentifier'] for r in s}),'| groundwater/spring',len(g))
    print('   types',dict(types))
    for o,d in sorted(byorg.items(), key=lambda kv:-kv[1]['results']):
        print('   ',o,'surface herb',d['results'],'sites',len(d['sites']),min(d['years']),max(d['years']),'det',d['det'])
    detail[label]={'herbicide_water_results':len(hw),'surface_water_herbicide_results':len(s),'surface_water_sites':len({r['MonitoringLocationIdentifier'] for r in s}),
       'groundwater_or_spring_herbicide_results':len(g),'location_types':dict(types),
       'by_org_surface':{o:{'results':d['results'],'sites':len(d['sites']),'years':[min(d['years']),max(d['years'])],'detections_numeric_gt0':d['det']} for o,d in byorg.items()}}
    return s
split('TN river', tnr); silr=split('Illinois R', ilr); split('LA county', la)
# key Illinois river sites
keys={}
for r in silr:
    nm=stations[r['MonitoringLocationIdentifier']]['MonitoringLocationName']
    if any(k in nm.lower() for k in ['watts','tahlequah']):
        k=r['MonitoringLocationIdentifier']; d=keys.setdefault(k,{'name':nm,'org':set(),'herb':0,'years':[],'types':stations[k]['MonitoringLocationTypeName']})
        d['org'].add(r['OrganizationIdentifier'])
        if r['ActivityMediaName']=='Water' and is_herb(r['CharacteristicName']): d['herb']+=1; d['years'].append(r['ActivityStartDate'][:4])
for k,d in keys.items(): print('KEY',k,d['name'],sorted(d['org']),d['types'],'herb',d['herb'],(min(d['years']),max(d['years'])) if d['years'] else None)
detail['illinois_river_key_sites']={k:{'name':d['name'],'orgs':sorted(d['org']),'type':d['types'],'herbicide_results':d['herb'],'years':[min(d['years']),max(d['years'])] if d['years'] else None} for k,d in keys.items()}
json.dump({'by_area_org':out,'surface_split':detail},open('wqp_summary.json','w'),indent=1)
