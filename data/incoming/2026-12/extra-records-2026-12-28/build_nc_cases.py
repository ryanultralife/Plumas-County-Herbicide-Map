#!/usr/bin/env python3
"""Normalize closed NCDA&CS pesticide case counts to North Carolina's 100 counties.

Writes county and county-year tables here and data/nc/pesticide_cases.json.
Multi-county and blank values stay in separate buckets; no case is split.
"""
import csv, json, os, collections
from decimal import Decimal

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', 'ncda-cs-investigations')
OUT = os.path.normpath(os.path.join(HERE, '..', '..', '..', 'nc', 'pesticide_cases.json'))
COUNTIES = ('Alamance,Alexander,Alleghany,Anson,Ashe,Avery,Beaufort,Bertie,Bladen,Brunswick,Buncombe,Burke,Cabarrus,'
            'Caldwell,Camden,Carteret,Caswell,Catawba,Chatham,Cherokee,Chowan,Clay,Cleveland,Columbus,Craven,Cumberland,'
            'Currituck,Dare,Davidson,Davie,Duplin,Durham,Edgecombe,Forsyth,Franklin,Gaston,Gates,Graham,Granville,Greene,'
            'Guilford,Halifax,Harnett,Haywood,Henderson,Hertford,Hoke,Hyde,Iredell,Jackson,Johnston,Jones,Lee,Lenoir,'
            'Lincoln,Macon,Madison,Martin,McDowell,Mecklenburg,Mitchell,Montgomery,Moore,Nash,New Hanover,Northampton,'
            'Onslow,Orange,Pamlico,Pasquotank,Pender,Perquimans,Person,Pitt,Polk,Randolph,Richmond,Robeson,Rockingham,'
            'Rowan,Rutherford,Sampson,Scotland,Stanly,Stokes,Surry,Swain,Transylvania,Tyrrell,Union,Vance,Wake,Warren,'
            'Washington,Watauga,Wayne,Wilkes,Wilson,Yadkin,Yancey').split(',')
TOWNS = {'Monroe': 'Union', 'Cerro Gordo': 'Columbus', 'Charlotte': 'Mecklenburg', 'Fremont': 'Wayne'}
MULTI, BLANK = 'Multiple counties', 'County not reported'
BASE = ['total_cases', 'investigations', 'citizen_inquiries', 'herbicide_cases']
FULL = BASE + ['cases_with_civil_penalty', 'civil_penalty_usd']
LABEL = 'Closed NCDA&CS pesticide cases (investigations and citizen inquiries), not confirmed misuse and not applications'


def bucket(v):
    if v in COUNTIES:
        return v, 'county'
    if v in TOWNS:
        return TOWNS[v], 'county'
    if '/' in v and all(p.strip() in COUNTIES for p in v.split('/')):
        return MULTI, 'multi_county'
    if v in ('', '(blank)'):
        return BLANK, 'not_reported'
    raise ValueError(v)


def read(name):
    with open(os.path.join(SRC, name), newline='') as f:
        return list(csv.DictReader(f))


def aggregate(rows, cols, yearly):
    out, types, seen = {}, {}, collections.defaultdict(set)
    for r in rows:
        b, t = bucket(r['county'])
        types[b] = t
        if b != r['county']:
            seen[b].add(r['county'])
        k = (b, int(r['year'])) if yearly else (b,)
        acc = out.setdefault(k, {c: Decimal(0) for c in cols})
        for c in cols:
            acc[c] += Decimal(r[c])
    res = []
    order = {c: i for i, c in enumerate(COUNTIES + [MULTI, BLANK])}
    for k in sorted(out, key=lambda k: (order[k[0]], k[1:])):
        row = {'county': k[0], 'bucket_type': types[k[0]]}
        if yearly:
            row['year'] = k[1]
        for c in cols:
            v = out[k][c]
            row[c] = f'{v:.2f}' if c == 'civil_penalty_usd' else int(v)
        res.append(row)
    return res, seen


def totals(rows, cols):
    t = {c: sum(Decimal(str(r[c])) for r in rows) for c in cols}
    return {c: (f'{v:.2f}' if c == 'civil_penalty_usd' else int(v)) for c, v in t.items()}


def write(name, rows):
    with open(os.path.join(HERE, name), 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def main():
    assert len(set(COUNTIES)) == 100
    county, seen = aggregate(read('ncda-cs-counts-by-county.csv'), FULL, False)
    cy, _ = aggregate(read('ncda-cs-counts-by-county-year.csv'), BASE, True)
    t = totals(county, FULL)
    assert list(t.values()) == [1079, 437, 642, 411, 151, '203704.00'], t
    assert totals(cy, BASE) == {c: t[c] for c in BASE}
    for r in county:
        r['includes_reported_as'] = '; '.join(sorted(seen.get(r['county'], [])))
    write('nc-cases-by-county.csv', county)
    write('nc-cases-by-county-year.csv', cy)
    num = lambda r: {k: (float(v) if k == 'civil_penalty_usd' else v) for k, v in r.items()}
    def jrow(r):
        o = num(r)
        if 'includes_reported_as' in o:
            o['includes_reported_as'] = [x for x in o['includes_reported_as'].split('; ') if x]
        return o
    years = sorted({r['year'] for r in cy})
    by_year = read('ncda-cs-counts-by-year.csv')
    assert totals(by_year, FULL) == t
    doc = {
        'metadata': {
            'label': LABEL,
            'source': 'NCDA&CS Structural Pest Control and Pesticides Division, closed pesticide cases',
            'request_id': 'nc-ncdacs-pesticide-records',
            'years': [years[0], years[-1]],
            'year_note': 'Year of case initiation. One 2020 citizen inquiry is dated 2019 in the source.',
            'fields': {
                'total_cases': 'All closed cases',
                'investigations': 'Cases with an investigation number',
                'citizen_inquiries': 'Cases with a citizen-inquiry number',
                'herbicide_cases': 'Cases listing herbicide in their classification; a subset of total_cases',
                'cases_with_civil_penalty': 'Cases with a civil penalty assessed',
                'civil_penalty_usd': 'Civil penalties assessed, in US dollars',
            },
            'bucket_types': {
                'county': 'One of the 100 North Carolina counties',
                'multi_county': 'Cases reported for two counties, counted once here and in neither county',
                'not_reported': 'Cases with no county reported',
            },
            'towns_mapped': TOWNS,
            'counties_without_cases': [c for c in COUNTIES if c not in {r['county'] for r in county}],
            'county_year_note': 'Civil penalty fields are available only by county and statewide by year, not by county and year.',
        },
        'totals': num(t),
        'by_year': [{'year': int(r['year']), **num({c: (r[c] if c == 'civil_penalty_usd' else int(r[c])) for c in FULL})} for r in by_year],
        'by_county': [jrow(r) for r in county],
        'by_county_year': [jrow(r) for r in cy],
    }
    with open(OUT, 'w') as f:
        json.dump(doc, f, ensure_ascii=False, separators=(',', ':'))
        f.write('\n')
    print(len(county), len(cy), t, doc['metadata']['counties_without_cases'])
    for r in county[-2:]:
        print(r)


if __name__ == '__main__':
    main()
