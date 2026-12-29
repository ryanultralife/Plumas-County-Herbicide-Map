#!/usr/bin/env python3
"""Build the Caltrans D10/D11 work-order activity display file.

Reads the normalized work-order lists in ../caltrans-d10 and ../caltrans-d11 and
writes data/caltrans/work_orders.geojson with one point per placed work order.
A work order listed on several charge dates becomes one point that keeps every date.
Work orders are activity records, not applications.
"""
import csv, json, os, collections

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, '..', '..', '..', 'caltrans', 'work_orders.geojson'))
SOURCES = [
    ('D10', 'caltrans-d10/caltrans-d10-work-orders-2020-2026.csv', 'work_date', 'maintenance_or_inventory_flag', 'caltrans-d10'),
    ('D11', 'caltrans-d11/caltrans-d11-work-orders-2020-2026.csv', 'charge_date', 'maintenance_or_yard_flag', 'caltrans-d11'),
]
LABEL = 'Caltrans work order, not an application record'
CONFIDENCE = {
    'approx-segment-midpoint': ('moderate', 'Approximate: midpoint of a postmile range of 5 miles or less'),
    'low-long-range-midpoint': ('low', 'Low: midpoint of a postmile range longer than 5 miles'),
    'low-mixed-prefix': ('low', 'Low: the two postmile ends use different prefixes'),
    'low-gap-endpoint-average': ('low', 'Low: midpoint falls in a gap of the postmile layer; average of the two ends'),
    'low-snapped': ('low', 'Low: snapped to the nearest postmile'),
    'low-one-end-only': ('low', 'Low: only one end has a postmile; placed there'),
}
ACTIVITY = {'C21040': 'Chemical control, roadside', 'E12040': 'Chemical control, landscape'}
KIND = {
    'chemical_control': 'Chemical-control work order',
    'maintenance_or_yard': 'Work order whose comment mentions rig maintenance, yard, inventory or support work',
    'no_spray': 'Work order whose comment mentions no spraying; not shown as spraying',
}


def iso(d):
    if '/' in d:
        m, dd, y = d.split('/')
        return f'{y}-{m}-{dd}'
    return d


def pm(prefix, value):
    return (prefix + value) if value else None


def main():
    groups = collections.OrderedDict()
    unplaced = collections.Counter()
    rows = 0
    for dist, path, dcol, ycol, req in SOURCES:
        with open(os.path.join(HERE, '..', path), newline='') as f:
            for r in csv.DictReader(f):
                if not r['lat']:
                    unplaced[dist] += 1
                    continue
                rows += 1
                groups.setdefault((dist, r['work_order']), []).append((r, iso(r[dcol]), ycol, req))
    feats = []
    kinds = collections.Counter()
    by = collections.Counter()
    for (dist, wo), gs in groups.items():
        r = gs[0][0]
        assert all((g[0]['lat'], g[0]['lon'], g[0]['activity'], g[0]['year']) == (r['lat'], r['lon'], r['activity'], r['year']) for g in gs), wo
        flag = lambda name: any(g[0].get(g[2] if name == 'yard' else name) == 'Y' for g in gs)
        no_spray = flag('no_spray_flag') if dist == 'D11' else None
        yard = flag('yard')
        kind = 'no_spray' if no_spray else ('maintenance_or_yard' if yard else 'chemical_control')
        dates = sorted(g[1] for g in gs if g[1])
        level, _ = CONFIDENCE[r['placement_confidence']]
        p = {
            'district': dist, 'work_order': wo,
            'date': dates[0] if dates else None,
            'year': int(r['year']) if r['year'] else None,
            'activity': r['activity'],
            'kind': kind, 'county': r['county'], 'route': r['route'],
            'from_pm': pm(r['from_pm_prefix'], r['from_pm']), 'to_pm': pm(r['to_pm_prefix'], r['to_pm']),
            'placement': r['placement_confidence'], 'confidence': 'Moderate' if level == 'moderate' else 'Low',
            'product_named_in_comment': flag('product_named_in_comment'),
            'quantity_in_comment': flag('quantity_in_comment') if dist == 'D11' else None,
            'no_spray_flag': no_spray, 'yard_flag': yard,
        }
        if len(gs) > 1:
            p['dates'] = dates
        if dist == 'D10' and r['date_note']:
            p['date_note'] = r['date_note']
        kinds[kind] += 1
        by[f"{dist} {r['county']}"] += 1
        feats.append({'type': 'Feature', 'id': f'{dist}:{wo}',
                      'geometry': {'type': 'Point', 'coordinates': [round(float(r['lon']), 5), round(float(r['lat']), 5)]},
                      'properties': p})
    meta = {
        'label': LABEL,
        'record_type': 'caltrans_work_order_activity_not_application',
        'description': 'Caltrans IMMS chemical-control work orders. They carry no reliable product amounts, are not application records and are not part of any application total.',
        'coverage': 'San Diego and Imperial counties (District 11) and State Route 99 in Stanislaus County (District 10) only.',
        'work_orders': len(feats),
        'source_rows': rows,
        'extra_dates_merged': rows - len(feats),
        'work_orders_by_county': dict(by),
        'work_orders_by_kind': dict(kinds),
        'unplaced_source_rows': dict(unplaced),
        'placement': {k: {'confidence': v[0].capitalize(), 'text': v[1]} for k, v in CONFIDENCE.items()},
        'activities': ACTIVITY,
        'kinds': KIND,
        'field_notes': 'activity and placement are codes explained in activities and placement. Each feature id is district:work_order. Every feature is a ' + LABEL + '.',
        'flags_note': 'Flags are keyword matches on comment text, which is not published. no_spray_flag and quantity_in_comment are null for District 10 because those flags were not derived there. Do not present no_spray or maintenance_or_yard work orders as spraying.',
        'dates_note': 'dates is present only when a work order was charged on more than one day; date is the first of them. District 10 dates come from comment text.',
        'sources': ['data/incoming/2026-12/' + s[1] for s in SOURCES],
        'request_ids': [s[4] for s in SOURCES],
    }
    with open(OUT, 'w') as f:
        json.dump({'type': 'FeatureCollection', 'name': 'caltrans_work_orders', 'metadata': meta, 'features': feats},
                  f, ensure_ascii=False, separators=(',', ':'))
        f.write('\n')
    print(len(feats), rows, dict(by), dict(kinds), dict(unplaced))


if __name__ == '__main__':
    main()
