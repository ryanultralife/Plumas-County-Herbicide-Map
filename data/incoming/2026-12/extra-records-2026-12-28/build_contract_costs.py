#!/usr/bin/env python3
"""Write data/reference/contract_costs.json, grouped by cost basis. No totals are computed."""
import csv, json, os, collections

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCES = ['contract-costs.csv', os.path.join('..', 'merced-redding-2026-12-29', 'contract-costs.csv'),
           os.path.join('..', 'ukiah-2026-12-29', 'contract-costs.csv'),
           os.path.join('..', 'moreno-valley-2026-12-29', 'contract-costs.csv'),
           os.path.join('..', 'burbank-cathedral-city-2026-12-29', 'contract-costs.csv'),
           os.path.join('..', 'eve-us-small-releases-2026-12-29', 'contract-costs.csv')]
OUT = os.path.normpath(os.path.join(HERE, '..', '..', '..', 'reference', 'contract_costs.json'))


def main():
    rows = []
    for name in SOURCES:
        with open(os.path.join(HERE, name), newline='') as f:
            rows += list(csv.DictReader(f))
    groups = collections.OrderedDict()
    for r in rows:
        g = groups.setdefault(r['basis'], {'basis': r['basis'], 'basis_label': r['basis_label'], 'figures': []})
        fig = {k: v for k, v in r.items() if v and k not in ('basis', 'basis_label', 'label')}
        fig['amount_usd'] = float(fig['amount_usd'])
        g['figures'].append(fig)
    doc = {
        'metadata': {
            'label': rows[0]['label'],
            'figure_count': len(rows),
            'basis_note': 'Each figure has its own basis and unit. Do not add figures from different bases, and do not add overlapping figures such as a table total and its line items.',
        },
        'groups': list(groups.values()),
    }
    with open(OUT, 'w') as f:
        json.dump(doc, f, ensure_ascii=False, indent=1)
        f.write('\n')
    print(len(rows), len(groups))


if __name__ == '__main__':
    main()
