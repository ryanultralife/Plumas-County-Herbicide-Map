import json,subprocess,urllib.parse,sys
B='https://apps.fs.usda.gov/arcx/rest/services/EDW/EDW_ActivityFactsCommonAttributes_01/MapServer/0/query'
def get(params):
    args=['curl','-s','--http1.1','--tlsv1.2','-G',B]
    for k,v in params.items(): args+=['--data-urlencode',f'{k}={v}']
    for i in range(4):
        out=subprocess.run(args,capture_output=True,text=True).stdout
        try: return json.loads(out)
        except Exception: pass
    raise SystemExit('fail '+out[:200])
st=sys.argv[1]
rows=[];off=0
while True:
    d=get({'where':f"state_abbr = '{st}' AND method LIKE '%Chemical%'",'outFields':'*','returnGeometry':'true','outSR':'4326','f':'json','resultOffset':off,'resultRecordCount':1000,'orderByFields':'objectid'})
    fs=d.get('features',[])
    rows+=fs; off+=len(fs)
    if len(fs)<1000: break
json.dump(rows,open(f'facts_{st}.json','w'))
print(st,len(rows))
