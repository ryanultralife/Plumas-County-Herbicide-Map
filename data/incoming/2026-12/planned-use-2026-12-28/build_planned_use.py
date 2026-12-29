#!/usr/bin/env python3
"""Build the planned-use display layer from the per-notice records in this folder.

One map feature per distinct plan. Amended notices are collapsed into their
notice group; separate notices that list the same harvest document stay
separate inside the feature's notice list. Planned use only: nothing here is
a confirmed application and nothing is added to application totals.
"""
import csv, json, collections, os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, '..', '..', '..', 'planned_use', 'planned_use.geojson'))
STATUS = 'planned_use_not_confirmed_application'
LABEL = 'Planned use, not a confirmed application'
METHOD = {
    'calfire_thp_match': 'CAL FIRE timber harvest plan match (a point inside the plan area)',
    'plss_listed_sections_centroid': 'Approximate: centre of the PLSS sections listed in the notice',
    'plss_listed_sections_centroid_coarsened_for_privacy': 'Approximate: centre of the PLSS sections listed in the notice',
    'source_coordinates': 'Coordinates stated in the source document',
}
ROLE_ORDER = {'standalone': 0, 'original': 0, 'revised_spreadsheet_version': 1, 'amendment': 2, 'addendum': 2}


def rows(name):
    with open(os.path.join(HERE, name), newline='') as f:
        return list(csv.DictReader(f))


def split(s):
    return [x for x in s.split('; ') if x]


def union(seqs):
    out = []
    for seq in seqs:
        for x in seq:
            if x not in out:
                out.append(x)
    return out


def num(s):
    return float(s) if s else None


def feature(lon, lat, props):
    return {'type': 'Feature', 'geometry': {'type': 'Point', 'coordinates': [float(lon), float(lat)]}, 'properties': props}


def main():
    notices = {r['notice_id']: r for r in rows('timber-notices.csv')}
    groups = collections.defaultdict(list)
    for n in notices.values():
        groups[n['notice_group_id']].append(n)
    entries = rows('timber-notice-entries.csv')
    plans = collections.OrderedDict()
    for e in entries:
        if e['plan_id']:
            plans.setdefault(e['plan_id'], []).append(e)
    feats = []
    unmapped = collections.Counter()
    for pid, es in plans.items():
        es = sorted(es, key=lambda e: (e['notification_year'], notices[e['notice_group_id']]['letter_date'], ROLE_ORDER[e['notice_role']]))
        loc = [e for e in es if e['lat']]
        if not loc:
            unmapped['timber'] += 1
            continue
        assert len({(e['lat'], e['lon'], e['county'], e['doc_kind'], e['location_method']) for e in loc}) == 1, pid
        last = es[-1]
        thp = es[0]['doc_kind'] == 'THP'
        by = collections.OrderedDict()
        for e in es:
            by.setdefault(e['notice_group_id'], []).append(e)
        nl = []
        for gid, ges in by.items():
            chain = sorted(groups[gid], key=lambda n: ROLE_ORDER[n['notice_role']])
            nl.append({
                'notice_group_id': gid,
                'year': int(ges[0]['notification_year']),
                'letter_date': notices[gid]['letter_date'] or None,
                'operator': ges[0]['operator'],
                'listed_in': [{'notice_id': e['notice_id'], 'role': e['notice_role'], 'entry_id': e['entry_id']} for e in ges],
                'chain': [n['notice_id'] for n in chain],
                'amended': len(chain) > 1,
                'chemicals': union(split(e['planned_chemicals']) for e in ges),
                'chemicals_basis': ges[-1]['chemicals_basis'],
            })
        feats.append(feature(loc[0]['lon'], loc[0]['lat'], {
            'plan_id': pid,
            'category': 'timber',
            'plan_kind': es[0]['doc_kind'],
            'doc_id': es[0]['harvest_doc_id'] or None,
            'name': next((e['plan_name'] for e in reversed(es) if e['plan_name']), None),
            'county': es[0]['county'],
            'operators': union([e['operator']] for e in es),
            'timber_owner': es[0]['thp_timber_owner'] or None,
            'years': sorted({n['year'] for n in nl}),
            'first_year': nl[0]['year'],
            'last_year': nl[-1]['year'],
            'notice_count': len(nl),
            'entry_count': len(es),
            'has_amendment': any(n['amended'] for n in nl),
            'notices': nl,
            'chemicals': union(n['chemicals'] for n in nl),
            'location_method': es[0]['location_method'],
            'location_note': METHOD[es[0]['location_method']],
            'confidence': 'medium' if thp else 'low',
            'plan_acres': num(es[0]['thp_plan_acres']),
            'plan_acres_basis': es[0]['thp_plan_acres_basis'] or None,
            'plan_acres_label': 'Harvest plan area, not treated acres' if thp else None,
            'thp_plan_status': last['thp_plan_status'] or None,
            'practice': None,
            'same_property_plan_id': None,
            'application_status': STATUS,
            'label': LABEL,
            'source': 'cvrwqcb-pra279-timber-nois',
        }))
    for c in rows('cfip-vmp-plans.csv'):
        if not c['lat']:
            unmapped['cfip_vmp'] += 1
            continue
        y = int(c['notification_year'])
        chem = split(c['planned_chemicals'])
        feats.append(feature(c['lon'], c['lat'], {
            'plan_id': c['plan_id'],
            'category': 'cfip_vmp',
            'plan_kind': c['program'],
            'doc_id': c['project_id'] or None,
            'name': c['plan_name'] or None,
            'county': c['county'],
            'operators': [c['operator']],
            'timber_owner': None,
            'years': [y], 'first_year': y, 'last_year': y,
            'notice_count': 1, 'entry_count': 1, 'has_amendment': False,
            'notices': [{'notice_group_id': c['plan_id'], 'year': y, 'letter_date': c['notification_date'],
                         'operator': c['operator'], 'listed_in': [], 'chain': [], 'amended': False,
                         'chemicals': chem, 'chemicals_basis': c['chemicals_basis']}],
            'chemicals': chem,
            'location_method': c['location_method'],
            'location_note': METHOD[c['location_method']],
            'confidence': c['confidence'],
            'plan_acres': num(c['planned_herbicide_acres']),
            'plan_acres_basis': c['planned_acres_basis'],
            'plan_acres_label': 'Planned acres as stated in the plan, not treated acres',
            'thp_plan_status': None,
            'practice': split(c['practice']) or None,
            'same_property_plan_id': c['same_property_plan_id'] or None,
            'application_status': STATUS,
            'label': LABEL,
            'source': 'cvrwqcb-pra279-cfip-vmp',
        }))
    ids = [f['properties']['plan_id'] for f in feats]
    assert len(ids) == len(set(ids))
    fc = {
        'type': 'FeatureCollection',
        'name': 'planned_use',
        'metadata': {
            'label': LABEL,
            'application_status': STATUS,
            'description': 'Planned herbicide use named in timber notices of intent and CFIP/VMP plans released by the Central Valley Water Board. These are plans, not confirmed applications, and are not part of any application total.',
            'acres_note': 'plan_acres has different bases. THP acres are the harvest plan area, not treated acres. Do not sum plan_acres across plans.',
            'location_methods': METHOD,
            'feature_count': len(feats),
            'unmapped_plans': dict(unmapped),
            'records': 'data/incoming/2026-12/planned-use-2026-12-28/',
            'contract_scope_table': 'data/incoming/2026-12/planned-use-2026-12-28/shasta-contract-scope.csv',
        },
        'features': feats,
    }
    with open(OUT, 'w') as f:
        json.dump(fc, f, ensure_ascii=False, separators=(',', ':'))
        f.write('\n')
    print(len(feats), dict(unmapped), len(plans))


if __name__ == '__main__':
    main()
