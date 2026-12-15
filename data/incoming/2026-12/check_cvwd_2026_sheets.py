#!/usr/bin/env python3
"""Compare the first reading of the CVWD 2026 sheets with an independent second reading of a sample of pages.

Inputs (data/incoming/2026-12/cvwd/): cvwd-2026-sheets-reads-firstpass.jsonl (all pages, before any correction), cvwd-2026-sheets-reread.jsonl (sample).
Output: cvwd-2026-sheets-check.csv (per page, per field) and cvwd-2026-sheets-check-summary.json.

Field agreement rules (the second reader never saw the first reading):
  date      both date_iso equal (both blank counts as agree)
  location  words match after lower-casing and dropping punctuation: ratio >= 0.8 (difflib) counts as agree
  length    both length_ft equal (both blank counts as agree)
  mix       water, AquaMaster and surfactant values all equal (all blank on both sides counts as agree)
  margin    the same set of margin amounts (none on both sides counts as agree)
A page "agrees" only if every field agrees and the number of applications is the same.
"""
import os, json, csv, re, difflib
HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, 'cvwd')


def load(p):
    return {j['page_id']: j for j in (json.loads(l) for l in open(p) if l.strip())}


def words(s):
    return ' '.join(re.sub(r'[^a-z0-9 ]', ' ', (s or '').lower()).split())


def cmp_app(a, b):
    out = {}
    out['date'] = (a.get('date_iso') or '') == (b.get('date_iso') or '')
    la, lb = words(a.get('location_text')), words(b.get('location_text'))
    out['location'] = (la == lb) or (la != '' and lb != '' and difflib.SequenceMatcher(None, la, lb).ratio() >= 0.8)
    out['length'] = a.get('length_ft') == b.get('length_ft')
    ma, mb = a.get('mix') or {}, b.get('mix') or {}
    k = ('tank_water_gal', 'aquamaster_gal', 'surfactant_amount')
    out['mix'] = all(ma.get(x) == mb.get(x) for x in k)
    pa = sorted(re.sub(r'\s', '', str(m.get('amount_as_written', ''))) for m in a.get('margin_products') or [])
    pb = sorted(re.sub(r'\s', '', str(m.get('amount_as_written', ''))) for m in b.get('margin_products') or [])
    out['margin'] = pa == pb
    return out


def main():
    r1 = load(os.path.join(D, 'cvwd-2026-sheets-reads-firstpass.jsonl'))
    r2 = load(os.path.join(D, 'cvwd-2026-sheets-reread.jsonl'))
    fields = ['date', 'location', 'length', 'mix', 'margin']
    rows, tot = [], {f: [0, 0] for f in fields}
    pages_ok = 0
    for pid in sorted(r2):
        a1, a2 = r1[pid]['applications'], r2[pid]['applications']
        if len(a1) != len(a2):
            rows.append([pid, 'application_count_differs'] + [''] * 5 + ['disagree'])
            continue
        res = {f: True for f in fields}
        for x, y in zip(a1, a2):
            c = cmp_app(x, y)
            for f in fields:
                res[f] = res[f] and c[f]
        for f in fields:
            tot[f][0] += res[f]; tot[f][1] += 1
        ok = all(res.values()); pages_ok += ok
        rows.append([pid, ''] + [('agree' if res[f] else 'differ') for f in fields] + ['agree' if ok else 'disagree'])
    with open(os.path.join(D, 'cvwd-2026-sheets-check.csv'), 'w', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(['page_id', 'note'] + fields + ['page_result'])
        w.writerows(rows)
    s = {'pages_compared': len(r2), 'pages_all_fields_agree': pages_ok,
         'page_agreement_rate': round(pages_ok / len(r2), 3),
         'field_agreement': {f: {'agree': tot[f][0], 'of': tot[f][1], 'rate': round(tot[f][0] / tot[f][1], 3)} for f in fields}}
    json.dump(s, open(os.path.join(D, 'cvwd-2026-sheets-check-summary.json'), 'w'), indent=1)
    print(json.dumps(s, indent=1))


if __name__ == '__main__':
    main()
