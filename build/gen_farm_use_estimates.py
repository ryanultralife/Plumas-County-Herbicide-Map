#!/usr/bin/env python3
"""Build data/farm_use_estimates.json from an export of staging.us_county_estimates.

The table holds the USGS county estimates (kilograms, low and high). Export these rows as JSON and pass the file:

  select 'state' as level, state_fips as area, upper(compound) as compound, year,
         sum(epest_low_kg)*2.20462262 as low_lb, sum(epest_high_kg)*2.20462262 as high_lb, count(*) as counties
  from staging.us_county_estimates
  where upper(compound) in ('PARAQUAT','ATRAZINE','DICAMBA','2,4-D') group by 2,3,4
  union all
  select 'txcounty', right(county_fips,3), upper(compound), year, epest_low_kg*2.20462262, epest_high_kg*2.20462262, 1
  from staging.us_county_estimates
  where state_fips='48' and upper(compound)='ATRAZINE'

A year with no row stays out of the file, and the page shows it as "no data", never as zero.
"""
import json, os, sys

FIPS = dict(zip(
    '01 04 05 06 08 09 10 12 13 16 17 18 19 20 21 22 23 24 25 26 27 28 29 30 31 32 33 34 35 36 37 38 39 40 41 42 44 45 46 47 48 49 50 51 53 54 55 56'.split(),
    'AL AZ AR CA CO CT DE FL GA ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY'.split()))
NAMES = {'PARAQUAT': 'paraquat', 'ATRAZINE': 'atrazine', 'DICAMBA': 'dicamba', '2,4-D': '2,4-D'}
COAST = {'007': 'Aransas', '039': 'Brazoria', '057': 'Calhoun', '167': 'Galveston', '239': 'Jackson', '321': 'Matagorda',
         '355': 'Nueces', '391': 'Refugio', '409': 'San Patricio', '469': 'Victoria'}


def main(src):
    rows = json.load(open(src))
    states, coast = {}, {}
    for r in rows:
        lo, hi = float(r['low_lb'] or 0), float(r['high_lb'])
        if r['level'] == 'state':
            st = states.setdefault(FIPS[r['area']], {n: {} for n in NAMES.values()})
            st[NAMES[r['compound']]][str(r['year'])] = [round(lo), round(hi)]
        elif r['area'] in COAST:
            c = coast.setdefault(str(r['year']), [0, 0, 0])
            c[0] += lo; c[1] += hi; c[2] += 1
    for y, c in sorted(coast.items()):
        if c[2] < len(COAST):
            print(f'{y}: {len(COAST) - c[2]} coastal county without an estimate, so it adds nothing to the sum')
    out = {
        'about': 'Federal estimates of farm use in pounds a year, low and high. Not spray records. Built by build/gen_farm_use_estimates.py.',
        'source': 'U.S. Geological Survey, Pesticide National Synthesis Project, county estimates 2013-2019',
        'source_url': 'https://water.usgs.gov/nawqa/pnsp/usage/maps/county-level/',
        'years': list(range(2013, 2020)),
        'preliminary': [2018, 2019],
        'states': {k: states[k] for k in sorted(states) if k != 'CA'},
        'groups': [{'state': 'TX', 'product': 'atrazine', 'name': 'Gulf Coast only',
                    'covers': '10 counties from Corpus Christi to Galveston: ' + ', '.join(COAST[k] for k in sorted(COAST, key=COAST.get)),
                    'years': {y: [round(coast[y][0]), round(coast[y][1])] for y in sorted(coast)}}],
    }
    path = os.path.join(os.path.dirname(__file__), '..', 'data', 'farm_use_estimates.json')
    with open(path, 'w') as f:
        head = json.dumps({k: v for k, v in out.items() if k not in ('states', 'groups')}, indent=2, ensure_ascii=False)[:-2]
        f.write(head + ',\n  "states": {\n' + ',\n'.join(f'    {json.dumps(k)}: {json.dumps(v)}' for k, v in out['states'].items()) + '\n  },\n  "groups": ' + json.dumps(out['groups'], ensure_ascii=False) + '\n}\n')
    json.load(open(path))
    print(len(out['states']), 'states')


if __name__ == '__main__':
    main(sys.argv[1])
