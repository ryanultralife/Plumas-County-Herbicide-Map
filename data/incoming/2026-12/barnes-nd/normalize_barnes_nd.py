#!/usr/bin/env python3
"""Barnes County Weed Board (ND) GPS spray-logger exports: one staged row per distinct logger application (AppID).

Reads the Spray_Polygons and Spray_MultiPolygons layers of the three JobShp exports (NoSpray layers are travel without spraying and are not used).
One row per AppID, never per polygon segment. Logger test jobs are excluded and listed separately.
Applicator names, license numbers, logger serials and weather values are not written.

Usage: python3 normalize_barnes_nd.py <folder with extracted JobShp_Export_* folders> [output folder]
"""
import csv, json, collections, datetime
import glob, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from shp_read import read_shapes, read_dbf, shape_point
ROOT = sys.argv[1]  # folder holding the three extracted JobShp_Export_* folders
OUTDIR = sys.argv[2] if len(sys.argv) > 2 else os.path.dirname(os.path.abspath(__file__))
segs=[]
for d in sorted(glob.glob(os.path.join(ROOT, 'JobShp_Export_*'))):
    z=os.path.basename(d.rstrip('/'))
    for p in sorted(glob.glob(os.path.join(d, 'Spray_*.dbf'))):
        db=read_dbf(p); sh=read_shapes(p[:-4]+'.shp')
        assert len(db)==len(sh), (os.path.basename(p), len(db), len(sh))
        for r,s_ in zip(db,sh):
            if r['_deleted']: continue
            r['_pt']=shape_point(s_) if s_ else None; r['_zip']=z; r['_layer']=os.path.basename(p)[:-4]
            segs.append(r)
seen={}
for r in segs: seen.setdefault(r['LineID'], r)  # the 2025 and 2026 exports repeat 1,630 segments
segs=list(seen.values())
def dt(s):
    for fmt in ('%m/%d/%Y %I:%M:%S %p','%m/%d/%Y %I:%M:%S','%m/%d/%Y %I:%M %p'):
        try: return datetime.datetime.strptime(s, fmt)
        except: pass
    raise ValueError(s)
apps=collections.defaultdict(list)
for r in segs: apps[r['AppID']].append(r)
import hashlib
# Job names that identify a private landowner are matched by SHA-256 so the names are not stored here.
PRIV_HASHES={'32ec6c9bc806de7f7f4f2fed8e25e8fa57dcfa9412ee95e55d6607993cf7abc7','405a9b656309bf38a2a7f10884771a949a2c98910803b0f4734bb119de7567cc','ccc885a7be278ade133edb630a38ec99c6775eaf24cf49d0d72e6ed68d127bdf','8809e6dd251bd614af20bc7e2f16b5595d698e815c09d4b454d5bc7536575fbb'}
def priv_label(job):
    return 'Private landowner (withheld)' if hashlib.sha256(job.encode()).hexdigest() in PRIV_HASHES else job
K='nd_barnes_county_weed_board_logger_applications'
cols=['state_abbr','source_key','record_id','year','county','operator','activity','chemical','acres','lat','lon','raw_props']
out=[]; excl=[]
for a,v in apps.items():
    job=v[0]['JobName'].strip()
    if 'test' in job.lower():
        excl.append((a,job,'logger test job')); continue
    starts=[dt(x['StartTime']) for x in v if x['StartTime']]
    ends=[dt(x['EndTime']) for x in v if x['EndTime']]
    d0=min(starts); d1=max(ends) if ends else d0
    pts=[x['_pt'] for x in v if x['_pt']]
    lat=sum(p[1] for p in pts)/len(pts); lon=sum(p[0] for p in pts)/len(pts)
    ca=sum(float(x['CalibAreaAC'] or 0) for x in v); ma=sum(float(x['MapAreaAC'] or 0) for x in v)
    vol=sum(float(x['SumVolGAL'] or 0) for x in v)
    chems=collections.Counter()
    for x in v:
        for i in range(1,9):
            c=x.get(f'Chem{i}','')
            if c:
                name,_,rest=c.partition(' - ')
                epa,_,qty=rest.partition(':')
                chems[(name.strip(), epa.strip())]+=1
    tmix=sorted(set(x['TankMix'] for x in v if x['TankMix']))
    cust=sorted(set(x['Customer'] for x in v if x['Customer']))
    label=priv_label(job)
    rp={'app_id':a,'job_name':label,'customer_as_recorded':cust,'start_date':d0.date().isoformat(),'end_date':d1.date().isoformat(),
        'tank_mix':tmix,'products':[{'product':n,'epa_reg_no':e} for (n,e) in sorted(chems)],
        'calibrated_area_acres':round(ca,3),'mapped_polygon_area_acres':round(ma,3),'volume_applied_gal':round(vol,3),
        'spray_polygon_segments':len(v),'segments_with_geometry':len(pts),
        'layers':sorted(set(x['_layer'] for x in v)),'export_files':sorted(set(x['_zip'] for x in v)),
        'location':'mean of the centroids of the application\'s spray polygon segments',
        'confidence':'low',
        'confidence_note':'The county warned that some logged spray amounts and weather values are inaccurate.'}
    if vol==0: rp['volume_note']='Logger recorded no volume for this application (0.00 gal); product not recorded.'
    out.append({'year':d0.year,'d0':d0,'record_id':f'nd_barnes_app_{a}','job':label,
        'chemical':'; '.join(sorted(set(n for n,_ in chems))) or 'not recorded',
        'acres':round(ca,3) if ca>0 else None,'lat':round(lat,6),'lon':round(lon,6),'rp':rp,
        'activity':'Noxious weed / roadside spraying (GPS spray-logger application)' + (' - bareground' if 'bareground' in job.lower() else '')})
out.sort(key=lambda r:(r['d0'], int(r['record_id'].split('_')[-1])))
with open(os.path.join(OUTDIR, 'nd_barnes_county_weed_board_logger_applications.csv'),'w',newline='') as f:
    w=csv.writer(f); w.writerow(cols)
    for r in out:
        w.writerow(['ND',K,r['record_id'],r['year'],'Barnes','Barnes County Weed Board',r['activity'],r['chemical'],'' if r['acres'] is None else r['acres'],r['lat'],r['lon'],json.dumps(r['rp'],ensure_ascii=False,sort_keys=True)])
with open(os.path.join(OUTDIR, 'nd_barnes_county_weed_board_excluded_test_applications.csv'),'w',newline='') as f:
    w=csv.writer(f); w.writerow(['app_id','job_name','reason']); w.writerows(sorted(excl))
print('barnes staged', len(out), 'excluded test apps', len(excl))
print('by year', sorted(collections.Counter(r['year'] for r in out).items()))
print('with calibrated acres', sum(1 for r in out if r['acres'] is not None), 'sum calib acres', round(sum(r['acres'] or 0 for r in out),1))
print('sum mapped area', round(sum(r['rp']['mapped_polygon_area_acres'] for r in out),1), 'sum gal', round(sum(r['rp']['volume_applied_gal'] for r in out),1))
print('zero volume', sum(1 for r in out if r['rp']['volume_applied_gal']==0))
print('dates', out[0]['rp']['start_date'], max(r['rp']['end_date'] for r in out))
print('withheld job labels', sum(1 for r in out if r['job'].startswith('Private')))
print('segments staged', sum(r['rp']['spray_polygon_segments'] for r in out))
