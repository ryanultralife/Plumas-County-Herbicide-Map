#!/usr/bin/env python3
"""Pull every chemical-method USFS FACTS treatment in Forest Service Region 05
for the California counties on the map, in the same row shape as
scraper/sources/facts.py (app_id facts:{objectid}), and write
data/raw/usfs-facts/facts_r05_ca_<date>.csv.

Load with ON CONFLICT (app_id) DO NOTHING, so rows already in
public.applications (including every status='planned' row) stay exactly as they are.

Usage: python data/incoming/2026-12/usfs-facts-refresh/pull_facts_r05.py
"""
import csv, json, os, sys, time, urllib.parse, urllib.request
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'scraper'))
import lib

BASE = ("https://apps.fs.usda.gov/arcx/rest/services/EDW/"
        "EDW_ActivityFactsCommonAttributes_01/MapServer/0/query")
OUTFIELDS = ("objectid,latitude,longitude,activity,method,fiscal_year_completed,"
             "fiscal_year_planned,date_completed,nbr_units_accomplished,nbr_units_planned,"
             "nepa_project_name,admin_district,county_name")
REGIONS = json.load(open(os.path.join(ROOT, 'scraper', 'regions.json')))['regions']
REGION_OF = {c['name'] if isinstance(c, dict) else c: k
             for k, v in REGIONS.items() for c in v['counties']}


def page(where, offset):
    q = urllib.parse.urlencode({"where": where, "outFields": OUTFIELDS,
                                "returnGeometry": "false", "f": "json",
                                "orderByFields": "objectid",
                                "resultOffset": offset, "resultRecordCount": 2000})
    for attempt in range(5):
        try:
            with urllib.request.urlopen(BASE + "?" + q, timeout=600) as r:
                d = json.load(r)
            if "error" in d:
                raise RuntimeError(d["error"])
            return d
        except Exception as e:
            print("  retry", attempt + 1, e, flush=True)
            time.sleep(20)
    sys.exit("FACTS API failed")


def main():
    counties = "','".join(sorted(REGION_OF))
    where = f"admin_region='05' AND method='Chemical' AND county_name IN ('{counties}')"
    pulled = time.strftime("%Y-%m-%d")
    rows, offset = [], 0
    while True:
        d = page(where, offset)
        feats = d.get("features", [])
        for ft in feats:
            a = ft["attributes"]
            yr = a.get("fiscal_year_completed") or a.get("fiscal_year_planned")
            rows.append({
                "app_id": f"facts:{a['objectid']}", "source": "facts",
                "region": REGION_OF.get(a.get("county_name")),
                "date": None, "year": yr, "lat": a.get("latitude"), "lon": a.get("longitude"),
                "county": a.get("county_name"),
                "land_type": lib.classify(activity=a.get("activity"), project=a.get("nepa_project_name")) or "federal",
                "owner": "USDA Forest Service", "product": None, "active_ingredient": None,
                "amount": a.get("nbr_units_accomplished") or a.get("nbr_units_planned"),
                "unit": "acres", "method": a.get("method"), "activity": a.get("activity"),
                "project": a.get("nepa_project_name"),
                "status": "completed" if (a.get("fiscal_year_completed") or 0) else "planned",
                "url": "https://www.fs.usda.gov/", "pulled": pulled})
        print(f"  offset {offset}: +{len(feats)}", flush=True)
        if not feats or (not d.get("exceededTransferLimit") and len(feats) < 2000):
            break
        offset += len(feats)
    out = os.path.join(ROOT, 'data', 'raw', 'usfs-facts', f'facts_r05_ca_{pulled}.csv')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=lib.COLUMNS)
        w.writeheader(); w.writerows(rows)
    print(f"wrote {out}: {len(rows)} rows, {len({r['app_id'] for r in rows})} distinct app_ids")


if __name__ == '__main__':
    main()
