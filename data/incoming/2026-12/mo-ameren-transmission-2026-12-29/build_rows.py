"""Build the staged Ameren Missouri completed transmission herbicide rows, 2017-2025.

Raw pulls are not committed. Set RAW_DIR to the folder holding:
  d<document id>.xlsx   the completed-work workbooks listed in FILINGS, from
                        https://efis.psc.mo.gov/Document/Display/<document id>
  hifld_mo.json         HIFLD transmission lines intersecting the Missouri bounding box
                        (-96, 35.8, -88.8, 41), each with its attributes and a GeoJSON "geom".
"""
import collections, csv, hashlib, json, math, os, re
from pathlib import Path
import openpyxl

HERE = Path(__file__).resolve().parent
RAW = Path(os.environ.get('RAW_DIR', HERE / 'raw'))
KEY = 'mo_ameren_transmission_herbicide_2017_2025'
COLS = ['state_abbr', 'source_key', 'record_id', 'year', 'county', 'operator', 'activity', 'chemical',
        'helicopter', 'acres', 'lat', 'lon', 'raw_props']

# year: (case number, filing id, document id)
FILINGS = {
    2017: ('EO-2018-0253', 101551, 15404),
    2018: ('EO-2019-0292', 120555, 17382),
    2019: ('EO-2020-0313', 120722, 26517),
    2020: ('EO-2021-0330', 209354, 13885),
    2021: ('EO-2022-0273', 110778, 17384),
    2022: ('EO-2023-0341', 111029, 26519),
    2023: ('EO-2024-0271', 587208, 777359),
    2024: ('EO-2025-0266', 639032, 867040),
    2025: ('EO-2026-0256', 641535, 871096),
}
# The 2019 workbook totals formula stops at row 126 and misses row 128 (2 miles in Q2).
# The 2019 annual report's 914 all-activity miles includes that row.
KNOWN_TOTAL_GAPS = {(2019, 2): 2.0}
CARRY_OVER_2025 = {'D', 'AG', 'AJ'}

ALIAS = {'RIVERMINES': 'RIVERMINE'}
OWNER = 'UNION ELECTRIC CO - (MO)'
TOL = 0.12


def clean(s):
    return ' '.join(str(s).split()) if s is not None else ''


def norm(s):
    s = clean(s).upper().replace('.', '')
    s = re.sub(r'\s*\(\d+KV\)', '', s)
    return ALIAS.get(s, s)


def dist(a, b):
    r = math.radians
    dx = r(b[0] - a[0]) * math.cos(r((a[1] + b[1]) / 2))
    return math.hypot(dx, r(b[1] - a[1])) * 3958.8


def parts(g):
    return [g['coordinates']] if g['type'] == 'LineString' else g['coordinates']


def length(pts):
    return sum(dist(p, q) for p, q in zip(pts, pts[1:]))


def midpoint(pts):
    half, run = length(pts) / 2, 0.0
    for p, q in zip(pts, pts[1:]):
        d = dist(p, q)
        if d and run + d >= half:
            t = (half - run) / d
            return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
        run += d
    return tuple(pts[0])


def endpoints(name):
    """Return (end A, end B, circuits) for a plain 'A-B n' line name, else None."""
    n = re.sub(r'\(\s*(partially )?paralleled circuits\s*\)', '', name, flags=re.I).strip()
    if '(' in n or re.search(r'tap|supply|expansion', n, re.I):
        return None
    bits = [b.strip() for b in n.split('-')]
    if len(bits) not in (2, 3):
        return None
    a, b = bits[0], bits[1]
    tail = bits[2] if len(bits) == 3 else ''
    m = re.match(r'^(.*?)\s+(\d+.*)$', b)
    if m:
        b, tail = m.group(1), m.group(2) + ' ' + tail
    if tail.strip() and not re.fullmatch(r'[\d&\s]+', tail):
        return None
    circuits = len(re.findall(r'\d+', tail)) or 1
    return norm(a), norm(b), circuits


def load_hifld():
    adj = collections.defaultdict(list)
    for h in json.load(open(RAW / 'hifld_mo.json')):
        if h['OWNER'] != OWNER or h['STATUS'] != 'IN SERVICE':
            continue
        ps = parts(h['geom'])
        if len(ps) != 1:
            continue
        pts = [tuple(p[:2]) for p in ps[0]]
        seg = dict(id=str(h['source_ID']), a=norm(h['SUB_1']), b=norm(h['SUB_2']), kv=h['VOLTAGE'],
                   pts=pts, mi=length(pts), inferred=h['INFERRED'])
        adj[seg['a']].append(seg)
        adj[seg['b']].append(seg)
    return adj


def other(seg, n):
    return seg['b'] if seg['a'] == n else seg['a']


def join(s1, s2):
    best = None
    for p in (s1['pts'], s1['pts'][::-1]):
        for q in (s2['pts'], s2['pts'][::-1]):
            gap = dist(p[-1], q[0])
            if best is None or gap < best[0]:
                best = (gap, p + q)
    return best[1] if best[0] < 0.5 else None


def match(adj, name, kv, cm):
    ep = endpoints(name)
    if not ep:
        return None, 'tap, supply or partial-line name'
    a, b, circuits = ep
    if a not in adj or b not in adj:
        return None, 'an endpoint is not named in HIFLD'
    cands = []
    for s in adj[a]:
        if s['kv'] != kv:
            continue
        o = other(s, a)
        if o == b:
            cands.append(([s], s['pts']))
        elif re.fullmatch(r'(TAP|UNKNOWN)\d+', o):
            for t in adj[o]:
                if t is not s and t['kv'] == kv and other(t, o) == b:
                    pts = join(s, t)
                    if pts:
                        cands.append(([s, t], pts))
    if not cands:
        return None, 'no HIFLD path at this voltage'
    ok = []
    for segs, pts in cands:
        mi = sum(s['mi'] for s in segs)
        for basis, target in (('circuit miles', cm), (f'circuit miles / {circuits}', cm / circuits)):
            if abs(mi - target) <= TOL * target:
                ok.append((segs, pts, mi, basis))
                break
    if not ok:
        return None, 'length differs by more than 12%'
    ok.sort(key=lambda c: (len(c[0]), c[0][0]['id']))
    mid = midpoint(ok[0][1])
    if any(dist(mid, midpoint(c[1])) > 1.0 for c in ok[1:]):
        return None, 'several HIFLD paths on different routes'
    segs, pts, mi, basis = ok[0]
    return dict(hifld_ids=[s['id'] for s in segs], hifld_endpoints=[a, b], hifld_kv=kv,
                hifld_miles=round(mi, 1), length_basis=basis,
                hifld_inferred=sorted({s['inferred'] for s in segs}),
                parallel_candidates=len(ok), lon=round(mid[0], 5), lat=round(mid[1], 5)), 'matched'


def main():
    adj = load_hifld()
    rows, checks, matches = [], [], {}
    for year, (case, filing, doc) in FILINGS.items():
        ws = openpyxl.load_workbook(RAW / f'd{doc}.xlsx', data_only=True)['AMO']
        grid = [list(r) for r in ws.iter_rows(values_only=True)]
        assert grid[0][1] == f'TV-F1-{year}' and 'Ameren MO' in grid[0][6]
        assert grid[3][:6] == ['Circuit Miles', 'Alpha Code', 'Line #', 'Line Name', 'ROW Name', 'Volt']
        j = grid[2].index('Ground Herbicide (L,H,B) Maintenance')
        k = grid[2].index('Aerial Herbicide Maintenance')
        assert grid[3][j:j + 4] == ['1st Q', '2nd Q', '3rd Q', '4th Q']
        t = next(i for i, r in enumerate(grid) if r[6] == 'Totals')
        sums = [0.0] * 4
        n = 0
        lines = set()
        for i in range(4, t):
            r = grid[i]
            assert not any(r[k:k + 4]), 'aerial herbicide found'
            for q in range(4):
                v = r[j + q]
                if v in (None, '', 0):
                    continue
                assert isinstance(v, (int, float)) and v > 0
                sums[q] += v
                n += 1
                lines.add(i)
                name, alpha, kv, cm = clean(r[3]), clean(r[1]), r[5], r[0]
                mk = (alpha, name, kv, cm)
                if mk not in matches:
                    matches[mk] = match(adj, name, kv, cm)
                m, why = matches[mk]
                rp = {
                    'record_type': 'completed transmission right-of-way herbicide work',
                    'line_name': name, 'alpha_code': alpha, 'voltage_kv': kv, 'circuit_miles': cm,
                    'quarter': q + 1, 'miles_treated': v,
                    'work_column': 'Ground Herbicide (L,H,B) Maintenance',
                    'case_number': case, 'filing_url': f'https://efis.psc.mo.gov/Case/FilingDisplay/{filing}',
                    'document_url': f'https://efis.psc.mo.gov/Document/Display/{doc}', 'sheet_row': i + 1,
                    'confidence': 'medium',
                }
                if r[2] is not None:
                    rp['line_number'] = r[2]
                if r[4] is not None:
                    rp['row_name'] = clean(r[4])
                if (year, q + 1) in KNOWN_TOTAL_GAPS and i + 1 > 126:
                    rp['total_note'] = 'row is outside the workbook totals formula range'
                if year == 2025 and alpha in CARRY_OVER_2025:
                    rp['carry_over_note'] = 'the 2025 Carry Over sheet lists postponed reclamation work on this line'
                if m:
                    rp['location_approximate'] = True
                    rp['loc_quality'] = 'approximate: midpoint of the matched HIFLD transmission line; treated stretch unknown'
                    rp['hifld_match'] = {x: y for x, y in m.items() if x not in ('lat', 'lon')}
                else:
                    rp['loc_quality'] = f'line name only; not mapped ({why})'
                rows.append({
                    'state_abbr': 'MO', 'source_key': KEY,
                    'record_id': f'{KEY}_{year}_r{i + 1}_q{q + 1}',
                    'year': year, 'county': '', 'operator': 'Ameren Missouri',
                    'activity': f'Transmission right-of-way ground herbicide, {name}, Q{q + 1} {year}, {v:g} miles',
                    'chemical': '', 'helicopter': 'false', 'acres': '',
                    'lat': m['lat'] if m else '', 'lon': m['lon'] if m else '',
                    'raw_props': json.dumps(rp, sort_keys=True, ensure_ascii=False),
                })
        printed = [float(grid[t][j + q] or 0) for q in range(4)]
        for q in range(4):
            gap = KNOWN_TOTAL_GAPS.get((year, q + 1), 0.0)
            assert abs(sums[q] - printed[q] - gap) < 1e-6, (year, q + 1, sums[q], printed[q])
        checks.append([year, case, filing, doc, len(lines), n, round(sum(sums), 2), round(sum(printed), 2)])
    out = HERE / 'mo-ameren-transmission-herbicide-2017-2025.csv'
    with open(out, 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=COLS, lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    with open(HERE / 'mo-ameren-totals-check.csv', 'w', newline='') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(['year', 'case_number', 'filing_id', 'document_id', 'lines', 'rows', 'extracted_miles', 'workbook_total_miles'])
        w.writerows(checks)
    with open(HERE / 'mo-ameren-line-matches.csv', 'w', newline='') as fh:
        w = csv.writer(fh, lineterminator='\n')
        w.writerow(['alpha_code', 'line_name', 'voltage_kv', 'circuit_miles', 'result', 'hifld_ids', 'hifld_miles', 'length_basis', 'lat', 'lon'])
        for (alpha, name, kv, cm), (m, why) in sorted(matches.items(), key=lambda x: (x[0][0], x[0][1], x[0][3])):
            m = m or {}
            w.writerow([alpha, name, kv, cm, why, ' '.join(m.get('hifld_ids', [])), m.get('hifld_miles', ''),
                        m.get('length_basis', ''), m.get('lat', ''), m.get('lon', '')])
    for c in checks:
        print(c)
    print('rows', len(rows), 'miles', round(sum(c[6] for c in checks), 2),
          'mapped', sum(1 for r in rows if r['lat'] != ''), 'sha256', hashlib.sha256(out.read_bytes()).hexdigest())
    print(collections.Counter(why for _, why in matches.values()))


if __name__ == '__main__':
    main()
