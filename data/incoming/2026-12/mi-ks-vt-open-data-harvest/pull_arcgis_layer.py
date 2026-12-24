import json, sys, urllib.request, urllib.parse, os
def get(u, p):
    return json.load(urllib.request.urlopen(u+'?'+urllib.parse.urlencode(p), timeout=180))
def pull(u, lid, name):
    meta = get(f'{u}/{lid}', {'f':'json'})
    oid = meta.get('objectIdField') or 'OBJECTID'
    feats=[]; off=0
    while True:
        d = get(f'{u}/{lid}/query', {'where':'1=1','outFields':'*','returnGeometry':'true','outSR':'4326','orderByFields':oid,'resultOffset':off,'resultRecordCount':1000,'f':'json'})
        fs = d.get('features', [])
        feats += fs
        if not fs or not d.get('exceededTransferLimit'): break
        off += len(fs)
    json.dump({'geometryType': meta.get('geometryType'), 'features': feats}, open(name+'.json','w'))
    print(name, len(feats), meta.get('geometryType'))
if __name__ == '__main__':
    pull(*sys.argv[1:4])
