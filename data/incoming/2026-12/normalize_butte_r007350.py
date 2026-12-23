#!/usr/bin/env python3
"""Butte County Public Works R007350-120426: monthly pesticide use reports, 2022-01 to 2026-07.

Input: the raw release folder (held outside git). Only the monthly "Pesticide Use Report" PDFs
(MSPUR non-agricultural monthly summary pesticide use reports, permit 0405016, commodity
40 rights of way) are parsed. Copies whose names end in " (1)" are skipped after checking by
SHA-256 that they are identical to the original.

The yearly spray-list workbooks and the CAL FIRE escape routes workbook in the same release are
already normalized in butte-pw/ (#138); their SHA-256 hashes are checked against that folder's
normalize_summary.json and nothing is re-derived.

The redacted no-spray agreements, the no-spray agreement form and the no-spray list are not
opened, named or derived from. The scanned report (no text layer) and the photo are not parsed;
they are only hashed and described in the README.

The monthly reports give month, product, registration number and gallons used on rights of way.
They have no road, location, acres, application count, method or coordinates, so nothing here
can be mapped.

Outputs (data/incoming/2026-12/butte/):
  butte-r007350-monthly-pur-lines.csv   one row per product line on the monthly reports
  butte-r007350-file-inventory.csv      one row per released file that can be named safely
  normalize_summary.json               counts, duplicate check, spray-list hash check

Optional overlap check against state PUR rows already in public.applications (read-only export,
columns year, mon, product, active_ingredient, lbs, app_id):
    python normalize_butte_r007350.py <raw folder> --pur-db-rows <export.json>
writes butte-r007350-pur-overlap.csv.

Usage (from the repo root):
    python data/incoming/2026-12/normalize_butte_r007350.py <raw folder>
"""
import os, sys, csv, json, re, html, hashlib, subprocess, collections

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'butte')
PRIOR = os.path.join(HERE, 'butte-pw', 'normalize_summary.json')


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def words(path):
    t = subprocess.run(['pdftotext', '-bbox', path, '-'], capture_output=True, text=True, check=True).stdout
    out = []
    for m in re.finditer(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>', t):
        x0, y0, x1, y1, w = m.groups()
        out.append((float(x0), float(y0), float(x1), float(y1), html.unescape(w)))
    return out


def parse_report(path):
    W = words(path)
    txt = ' '.join(w[4] for w in W)
    m = re.search(r'Butte (\d{1,2}) / (20\d\d)', txt)
    month, year = int(m.group(1)), int(m.group(2))
    doc = re.search(r'WEB\d+', txt)
    items = re.search(r'(\d+) items in', txt)
    sub = re.search(r'Submittal Status:\s*(Submitted to DPR|Draft)', txt)
    lines = []
    for w in W:
        if not re.fullmatch(r'\d+-\d+-[A-Z]{2}', w[4]):
            continue
        yc = (w[1] + w[3]) / 2
        band = [x for x in W if abs((x[1] + x[3]) / 2 - yc) <= 7]
        line_no = [x[4] for x in band if x[0] < 60 and x[4].isdigit()]
        prod = [x[4] for x in sorted(band, key=lambda x: (round(x[1]), x[0])) if 195 <= x[0] < 340]
        amt = [x[4] for x in band if 360 <= x[0] < 400 and re.fullmatch(r'[\d.,]+', x[4])]
        unit = [x[4] for x in band if 360 <= x[0] < 400 and not re.fullmatch(r'[\d.,]+', x[4])]
        comm = [x[4] for x in sorted(band, key=lambda x: x[0]) if 400 <= x[0] < 535]
        area = [x[4] for x in band if x[0] >= 535 and x[4] != '\u2014']
        appl = [x[4] for x in band if 340 <= x[0] < 360 and x[4] != '\u2014']
        lines.append(dict(line=int(line_no[0]) if line_no else None, reg_no=w[4], product=' '.join(prod),
                          amount=float(amt[0].replace(',', '')) if amt else None, unit=' '.join(unit),
                          n_appl=' '.join(appl), commodity=' '.join(comm), area=' '.join(area)))
    lines.sort(key=lambda l: -(l['line'] or 0))
    return dict(year=year, month=month, document=doc.group(0) if doc else '',
                items=int(items.group(1)) if items else None,
                submittal_status=sub.group(1) if sub else '', lines=lines)


def classify(name):
    if 'Pesticide_Use_Report' in name:
        return 'monthly_pur'
    if 'Spray_List_Road_Names' in name:
        return 'spray_list'
    if name.startswith('Cal_Fire_Emergency_Escape_Routes'):
        return 'calfire_escape_routes'
    if name.lower().endswith('.jpg'):
        return 'photo'
    if name.startswith('Scan') and name.lower().endswith('.pdf'):
        return 'scanned_report'
    if 'NO_SPRAY_AGREEMENT' in name.upper() and name.lower().endswith('.docx'):
        return 'no_spray_agreement_form'
    if 'accela' in name.lower():
        return 'no_spray_list'
    if 'Redacted' in name:
        return 'no_spray_agreement'
    return 'other'


WITHHELD = {'no_spray_agreement', 'no_spray_agreement_form', 'no_spray_list'}


def norm_product(p):
    return p.upper().replace(' ', '')


def overlap(rows, db):
    """Match each delivered line to a state PUR row of the same month and product by amount.
    State PUR stores pounds; the reports give gallons, so pounds per gallon is learned per
    product (and active ingredient) from months where exactly one state row matches."""
    fac = collections.defaultdict(list)
    for r in rows:
        m = [d for d in db if d['year'] == r['year'] and int(d['mon']) == r['month']
             and norm_product(d['product']) == norm_product(r['product']) and d['lbs'] is not None]
        if len(m) == 1 and r['amount']:
            fac[(norm_product(r['product']), m[0]['active_ingredient'])].append(float(m[0]['lbs']) / r['amount'])
    F = {k: sum(v) / len(v) for k, v in fac.items()}
    used, out = set(), []
    for r in rows:
        m = [d for d in db if d['year'] == r['year'] and int(d['mon']) == r['month']
             and norm_product(d['product']) == norm_product(r['product'])]
        hit = None
        for d in m:
            if d['lbs'] is None or d['app_id'] in used:
                continue
            f = F.get((norm_product(r['product']), d['active_ingredient']))
            if f and abs(float(d['lbs']) - r['amount'] * f) < 0.01 * max(1.0, float(d['lbs'])):
                hit = d
                break
        if hit:
            used.add(hit['app_id'])
            status, note = 'in_state_pur', 'pounds match gallons x product pounds-per-gallon'
        elif m and all(d['lbs'] is None for d in m):
            for d in m:
                used.add(d['app_id'])
            status, note = 'in_state_pur', 'same month and product; state PUR row has no pounds (adjuvant)'
        elif r['submittal_status'] == 'Draft':
            status, note = 'not_in_state_pur', 'report is a draft, not submitted to DPR'
        else:
            status, note = 'not_in_state_pur', 'no state PUR rows for this permit in this month'
        out.append(dict(year=r['year'], month=r['month'], document=r['document'], line=r['line'],
                        product=r['product'], amount=r['amount'], unit=r['unit'],
                        submittal_status=r['submittal_status'], overlap=status,
                        state_pur_app_id=hit['app_id'] if hit else '',
                        state_pur_lbs=hit['lbs'] if hit else '', note=note))
    extra = [d for d in db if d['app_id'] not in used]
    return out, extra, {f'{k[0]}|{k[1]}': round(v, 5) for k, v in F.items()}


def main():
    raw = sys.argv[1]
    db_path = sys.argv[sys.argv.index('--pur-db-rows') + 1] if '--pur-db-rows' in sys.argv else None
    os.makedirs(OUT, exist_ok=True)
    names = sorted(os.listdir(raw))
    hashes = {n: sha(os.path.join(raw, n)) for n in names}

    dups = []
    for n in names:
        m = re.match(r'^(.*) \(1\)(\.[^.]+)$', n)
        if m:
            orig = m.group(1) + m.group(2)
            dups.append(dict(identical_to_original=(orig in hashes and hashes[orig] == hashes[n]),
                             category=classify(n)))
    keep = [n for n in names if not re.search(r' \(1\)\.[^.]+$', n)]

    reports, rows = [], []
    for n in keep:
        if classify(n) != 'monthly_pur':
            continue
        rep = parse_report(os.path.join(raw, n))
        rep['file'] = n
        rep['sha256'] = hashes[n]
        reports.append(rep)
        for l in rep['lines']:
            rows.append(dict(year=rep['year'], month=rep['month'], document=rep['document'],
                             submittal_status=rep['submittal_status'], **l, source_file=n))
    reports.sort(key=lambda r: (r['year'], r['month']))
    rows.sort(key=lambda r: (r['year'], r['month'], -(r['line'] or 0)))

    cols = ['year', 'month', 'document', 'submittal_status', 'line', 'reg_no', 'product', 'amount', 'unit',
            'commodity', 'n_appl', 'area', 'source_file']
    with open(os.path.join(OUT, 'butte-r007350-monthly-pur-lines.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator='\n')
        w.writeheader()
        for r in rows:
            w.writerow({k: ('' if r[k] is None else r[k]) for k in cols})

    # inventory: nameable files by name; withheld no-spray material only as category counts
    inv = []
    withheld = collections.Counter()
    for n in names:
        c = classify(n)
        is_dup = bool(re.search(r' \(1\)\.[^.]+$', n))
        if c in WITHHELD:
            withheld[(c, 'duplicate_copy' if is_dup else 'file')] += 1
            continue
        note = ''
        label = n
        if c == 'scanned_report':
            label = 'scanned monthly report (4 pages, no text layer)'
        if is_dup:
            note = 'duplicate copy, identical SHA-256, skipped'
        inv.append(dict(file=label, category=c, sha256=hashes[n], bytes=os.path.getsize(os.path.join(raw, n)), note=note))
    inv.sort(key=lambda r: (r['category'], r['file']))
    with open(os.path.join(OUT, 'butte-r007350-file-inventory.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['file', 'category', 'sha256', 'bytes', 'note'], lineterminator='\n')
        w.writeheader()
        w.writerows(inv)

    prior = json.load(open(PRIOR))['sha256'] if os.path.exists(PRIOR) else {}
    spray_check = {k: (k in hashes and hashes[k] == v) for k, v in prior.items()}

    summary = dict(
        files_in_release=len(names),
        duplicate_copies=len(dups),
        duplicate_copies_identical=sum(d['identical_to_original'] for d in dups),
        unique_files=len(keep),
        by_category_unique=dict(collections.Counter(classify(n) for n in keep)),
        withheld_files={
            'redacted_no_spray_agreements': withheld[('no_spray_agreement', 'file')],
            'redacted_no_spray_agreement_duplicate_copies': withheld[('no_spray_agreement', 'duplicate_copy')],
            'no_spray_agreement_forms': withheld[('no_spray_agreement_form', 'file')],
            'no_spray_lists': withheld[('no_spray_list', 'file')],
            'no_spray_list_duplicate_copies': withheld[('no_spray_list', 'duplicate_copy')],
        },
        monthly_reports=len(reports),
        monthly_report_lines=len(rows),
        line_counts_match_report_item_counts=all(r['items'] == len(r['lines']) for r in reports),
        report_months=[f"{r['year']}-{r['month']:02d}" for r in reports],
        draft_reports=[f"{r['year']}-{r['month']:02d}" for r in reports if r['submittal_status'] == 'Draft'],
        lines_missing_unit=sum(1 for r in rows if not r['unit']),
        lines_with_area=sum(1 for r in rows if r['area']),
        lines_with_application_count=sum(1 for r in rows if r['n_appl']),
        gallons_by_year={str(y): round(sum(r['amount'] or 0 for r in rows if r['year'] == y), 1)
                         for y in sorted({r['year'] for r in rows})},
        spray_list_hashes_match_butte_pw=spray_check,
    )

    if db_path:
        db = json.load(open(db_path))
        ov, extra, F = overlap(rows, db)
        with open(os.path.join(OUT, 'butte-r007350-pur-overlap.csv'), 'w', newline='') as f:
            w = csv.DictWriter(f, fieldnames=list(ov[0].keys()), lineterminator='\n')
            w.writeheader()
            w.writerows(ov)
        summary['overlap'] = dict(
            state_pur_rows_for_permit_2022_2025=len(db),
            delivered_lines=len(ov),
            by_status=dict(collections.Counter(f"{o['overlap']}|{o['note']}" for o in ov)),
            state_pur_rows_not_matched_to_a_delivered_line=len(extra),
            unmatched_state_pur_rows=[dict(month=f"{d['year']}-{d['mon']}", product=d['product'], lbs=d['lbs'],
                                          app_id=d['app_id']) for d in extra],
            lbs_per_gallon_learned=F,
        )
    with open(os.path.join(OUT, 'normalize_summary.json'), 'w') as f:
        json.dump(summary, f, indent=1)
        f.write('\n')
    print(json.dumps({k: v for k, v in summary.items() if k != 'overlap'}, indent=1))
    if 'overlap' in summary:
        print(json.dumps({k: v for k, v in summary['overlap'].items() if k != 'lbs_per_gallon_learned'}, indent=1))


if __name__ == '__main__':
    main()
