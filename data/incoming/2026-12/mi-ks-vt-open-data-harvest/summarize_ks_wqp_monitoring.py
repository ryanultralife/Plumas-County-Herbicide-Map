"""Summarise Kansas WQP pesticide results (monitoring, catalogue only). Input: WQP Result CSV for statecode US:20, characteristicType Organics, Pesticide."""
import csv, collections, json, sys
csv.field_size_limit(10**9)
HERB = ['atrazine','alachlor','metribuzin','metolachlor','acetochlor','simazine','cyanazine','glyphosate','aminomethylphosphonic','2,4-d','dicamba','prometon','propazine','propachlor','butachlor','trifluralin','pendimethalin','diuron','hexazinone','tebuthiuron','bromacil','propanil','molinate','thiobencarb','bentazon','clomazone','dimethenamid','flufenacet','oxyfluorfen','norflurazon','oryzalin','ethalfluralin','eptc','butylate','triallate','picloram','triclopyr','imazapyr','aminopyralid','clopyralid','imazethapyr','imazaquin','sulfometuron','chlorsulfuron','nicosulfuron','metsulfuron','bensulfuron','halosulfuron','prosulfuron','primisulfuron','linuron','terbacil','acifluorfen','fomesafen','lactofen','fluometuron','bromoxynil','mcpa','mecoprop','dichlobenil','dacthal','chlorthal','ametryn','prometryn','pronamide','propyzamide','napropamide','quinclorac','mesotrione','isoxaflutole','sulfentrazone','carfentrazone','flumioxazin','saflufenacil','pyroxasulfone','flumetsulam','cloransulam','florasulam','penoxsulam','bispyribac','haloxyfop','fluazifop','sethoxydim','clethodim','paraquat','diquat','endothall','fluridone','2,4,5-t','silvex','dalapon','dichlorprop','mcpb','glufosinate']
S = collections.defaultdict(lambda: dict(results=0, sites=set(), y0=9999, y1=0, herb_water_results=0, herb_sites=set(), hy0=9999, hy1=0, herb_with_value=0, analytes=collections.Counter()))
for row in csv.DictReader(open(sys.argv[1], newline='', encoding='utf-8', errors='replace')):
    s = S[row['OrganizationIdentifier']]
    s['results'] += 1; s['sites'].add(row['MonitoringLocationIdentifier'])
    y = row['ActivityStartDate'][:4]
    if y.isdigit(): s['y0'] = min(s['y0'], int(y)); s['y1'] = max(s['y1'], int(y))
    c = row['CharacteristicName'].lower()
    if row['ActivityMediaName'] == 'Water' and any(h in c for h in HERB):
        s['herb_water_results'] += 1; s['herb_sites'].add(row['MonitoringLocationIdentifier']); s['analytes'][row['CharacteristicName']] += 1
        if y.isdigit(): s['hy0'] = min(s['hy0'], int(y)); s['hy1'] = max(s['hy1'], int(y))
        if row['ResultMeasureValue'].strip(): s['herb_with_value'] += 1
out = {}
for o, s in sorted(S.items(), key=lambda kv: -kv[1]['results']):
    out[o] = dict(results=s['results'], sites=len(s['sites']), years=[s['y0'], s['y1']], herb_water_results=s['herb_water_results'], herb_sites=len(s['herb_sites']), herb_years=[s['hy0'], s['hy1']] if s['herb_water_results'] else None, herb_with_value=s['herb_with_value'], top_herb_analytes=s['analytes'].most_common(6))
json.dump(out, open(sys.argv[2], 'w'), indent=1)
for o, v in out.items(): print(o, v)
