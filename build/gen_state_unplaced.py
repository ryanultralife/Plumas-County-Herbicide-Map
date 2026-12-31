#!/usr/bin/env python3
"""Write per-state mapped and unmapped counts from each state page document.

The live state pages already load those documents. This script saves the same
source totals so a later rebuild can ship them as data/state_unplaced.json.

It uses the public read-only page documents. It does not write to the database.

Usage
  python3 build/gen_state_unplaced.py
  python3 build/gen_state_unplaced.py --out data/state_unplaced.json

Use-type mapping for the per-state unplaced detail (other states)
  kind planned                                   planned or proposed treatments
  kind permit                                    permitted treatment areas
  activity mentions right-of-way, right of way
    or roadside                                  rights-of-way
  activity mentions mosquito                     public health and mosquito control
  source key matches usfs_facts, doi_fuels,
    blm_ or ferns                                forestry and federal land
  source key matches roadside, _row_, row_spray,
    highway, tollway, roads_, public_works_application,
    road_commission, crc_ or jj_spraying         rights-of-way
  source key matches mosquito, vector, tick,
    lamprey or black_fly                         public health and mosquito control
  source key matches structural                  structural pest control
  source key matches parks, park_, knotweed
    or lancaster_county_park                     parks and landscape maintenance
  source key matches aquatic                     aquatic and water areas
  otherwise                                      other public grounds and facilities
Pounds count only rows that store an amount in lb. NYC Local Law 37 rows store pounds of
product, not active ingredient; those are kept apart as product_lbs. Nothing is converted.

Do not run this against production from an automated change unless the owner
asks for a refresh. The map note can read the live document without this file.
"""
import argparse, json, os, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATES = 'AL AK AZ AR CO CT DE FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY'.split()


def public_client():
    text = open(os.path.join(ROOT, 'js', 'state-app.js'), encoding='utf-8').read()
    sb = text.split("var SB = '", 1)[1].split("'", 1)[0]
    key = text.split("var KEY = '", 1)[1].split("'", 1)[0]
    return sb, key


def page_doc(state):
    sb, key = public_client()
    req = urllib.request.Request(
        sb + '/rest/v1/rpc/state_page_data',
        data=json.dumps({'p_state': state, 'p_key': None, 'p_have': None}).encode(),
        headers={'apikey': key, 'Authorization': 'Bearer ' + key, 'Content-Type': 'application/json'},
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read())


def summarize(doc):
    sources = []
    rows = mapped = 0
    no_location = unmatched = 0
    for s in doc.get('sources') or []:
        r = int(s.get('rows') or 0)
        m = int(s.get('mapped') or 0)
        rows += r
        mapped += m
        missing = max(0, r - m)
        reason = 'no_location' if (s.get('kind') == 'summary' or m == 0) else 'unmatched'
        if missing:
            if reason == 'no_location':
                no_location += missing
            else:
                unmatched += missing
        sources.append({
            'key': s.get('key'),
            'label': s.get('label'),
            'kind': s.get('kind'),
            'rows': r,
            'mapped': m,
            'unmapped': missing,
        })
    unplaced = max(0, rows - mapped)
    return {
        'rows': rows,
        'mapped': mapped,
        'unmapped': unplaced,
        'unplaced_share_pct': None if not rows else round(100.0 * unplaced / rows, 2),
        'unplaced_reasons': {'no_location': no_location, 'unmatched': unmatched, 'held': 0},
        'sources': sources,
        'built': doc.get('built'),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default=os.path.join(ROOT, 'data', 'state_unplaced.json'))
    args = ap.parse_args()
    out = {
        'about': (
            'Per-state rows and mapped rows from each state page document. '
            'Unplaced is rows minus mapped. Built by build/gen_state_unplaced.py. '
            'Pounds are not in these documents, so they are omitted.'
        ),
        'states': {},
    }
    for st in STATES:
        out['states'][st] = summarize(page_doc(st))
        print(st, out['states'][st]['rows'], out['states'][st]['mapped'], out['states'][st]['unmapped'])
    with open(args.out, 'w', encoding='utf-8') as fh:
        json.dump(out, fh, indent=1, ensure_ascii=False)
        fh.write('\n')


if __name__ == '__main__':
    main()
