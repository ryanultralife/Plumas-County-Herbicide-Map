#!/usr/bin/env python3
"""Glenn County Public Works Agency: roadside herbicide application records, 2020-present
(Vegetative Environmental Management program), released 2026-12-22.

The release is 217 PDFs (386 pages) in these groups:
  * MSPURs 2020-2026: 17 monthly summary pesticide use reports (Non-Ag, Non-Prod Ag Monthly
    Report) for GLENN COUNTY VEM, permit 1100150, for months in 2022-2026. Each line is a
    product, the amount used that month and commodity 40 RIGHTS OF WAY. No road or location.
  * TimeCards: 119 scanned handwritten VEM timecards / daily logs (2021-2026) plus one
    inventory count sheet, and the 30-page Timecard Audit Trail (a cost accounting report of
    timecard hours by date, division, activity and road code, July 2019 to November 2026).
    The handwritten daily logs carry a date, products with amounts, and "Locations Treated"
    written as road names and road segments. They are not transcribed here.
  * Chemical Bids & RFPs, Master Purchase Agreements & Invoices: purchasing records.
  * Safety Training Records: not use records.

Nothing in the release is loaded. The monthly summary reports for 2022-2025 are the same
monthly filings already on the site as state PUR rows for this operator (permit 1100150),
which are county-level rows with no coordinates. The 2026 monthly reports are not on the site
yet, but they are also county-level rights-of-way totals with no location. The audit trail has
dates and road codes but no product or amount. The handwritten daily logs are the only records
with date, product and road together; they are scans, no OCR tool was used, and none of their
values are read here.

Outputs (data/incoming/2026-12/glenn-pw/):
  glenn-pw-file-inventory.csv        one row per released PDF (timecard files are numbered, see Privacy)
  glenn-pw-mspur-monthly-lines.csv   one row per product line on a monthly summary report
  glenn-pw-mspur-pur-overlap.csv     one row per monthly report: comparison with site PUR rows
  glenn-pw-timecard-audit-trail.csv  one row per audit trail line: date, division, activity, hours, road code
  normalize_summary.json             counts and checks

Usage (from the repo root):
    python3 data/incoming/2026-12/normalize_glenn_pw.py <raw release folder> [<pur overlap csv>]

The optional PUR overlap csv is an export of the site's PUR rows for permit 1100150 with
columns date, product, amount, unit. Without it the overlap file keeps the classes written
in PUR_MONTHS below, which were checked against the site database on 2026-12-22.

Privacy: timecard file names carry staff initials, and the forms carry employee names,
comments and vehicle mileage. Timecard files are listed by a sequence number, year folder and
date only. No names, initials, comments or mileage are written.
"""
import csv, hashlib, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'glenn-pw')
ZIP_SHA256 = '514abfbec792075c669dc092e13cbef0502229823db561b26085befd2f3b5959'

# Months (YYYY-MM) for which the site holds PUR rows for GLENN COUNTY VEM (permit 1100150),
# checked 2026-12-22. The site holds PUR through 2025 only.
PUR_MONTHS = {
    '2020-02', '2020-03', '2021-03', '2021-08', '2021-09', '2021-12',
    '2022-01', '2022-02', '2022-03', '2022-04', '2022-12',
    '2023-11', '2023-12', '2024-12',
    '2025-01', '2025-02', '2025-03', '2025-04', '2025-11', '2025-12',
}


def find_root(p):
    for cand in (p, *[os.path.join(p, d) for d in sorted(os.listdir(p)) if os.path.isdir(os.path.join(p, d))]):
        if os.path.isdir(os.path.join(cand, 'MSPURs 2020-2026')):
            return cand
    sys.exit('release folder not found')


def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as fh:
        for b in iter(lambda: fh.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def text(p):
    return subprocess.run(['pdftotext', '-layout', p, '-'], capture_output=True, text=True).stdout


def pages(p):
    n = subprocess.run(['pdfinfo', p], capture_output=True, text=True).stdout
    m = re.search(r'Pages:\s+(\d+)', n)
    return int(m.group(1)) if m else ''


def group_of(rel):
    parts = rel.split('/')
    top = parts[0]
    if top == 'TimeCards':
        if len(parts) == 2:
            return 'timecard_audit_trail'
        if 'Inventory' in parts[-1]:
            return 'inventory_count'
        return 'timecards_daily_logs'
    if top.startswith('MSPURs'):
        return 'monthly_summary_reports'
    if top.startswith('Chemical Bids'):
        return 'chemical_bids_rfps'
    if top.startswith('Master Purchase'):
        return 'purchase_agreements_invoices'
    if top.startswith('Safety'):
        return 'safety_training'
    return 'other'


def timecard_date(name, folder_year):
    # Names are M-D-YY, sometimes without the year. "1-13-16" in the 2026 folder is a day range
    # (Jan 13-16), not a year, so a third number is a year only when it matches the folder year.
    if re.match(r'\d{1,2}-\d{4}\b', name):
        return ''  # month and year only, no day
    m = re.match(r'(\d{1,2})-(\d{1,2})(?:-(\d{2,4}))?', name)
    if not m:
        return ''
    y = int(folder_year)
    if m.group(3) and len(m.group(3)) == 2 and 2000 + int(m.group(3)) not in (y, y + 1) \
            and int(m.group(2)) < int(m.group(3)) <= 31:
        pass  # day range within the month; keep the folder year
    elif m.group(3):
        y = int(m.group(3)) + 2000 if len(m.group(3)) == 2 else int(m.group(3))
    return f'{y:04d}-{int(m.group(1)):02d}-{int(m.group(2)):02d}'


def parse_mspur(p):
    t = text(p)
    L = t.splitlines()
    hdr = ''
    for i, l in enumerate(L):
        if 'Permit #' in l and i + 1 < len(L):
            hdr = ' '.join(L[i + 1].split())
    hm = re.search(r'(\d{7})\s+\d+\s+GLENN\s+(\d{1,2})/(\d{4})(?:\s+(\d+))?', hdr)
    st = re.search(r'Report Status:\s*(.*?)(?:\s+\d{1,2}/\d{1,2}/\d{4}.*)?$', t, re.M)
    sub = re.search(r'Submittal Status:\s*(.*?)\s*$', t, re.M)
    doc = re.search(r'Document #\s*\n\s*(\S+)', t)
    rows, on = [], False
    for l in L:
        if 'Treated' in l and 'Units' in l:
            on = True
            continue
        if not on or not l.strip():
            continue
        s = ' '.join(l.split())
        m = re.match(r'^(\d+)\s+(\S+)\s+(.+?)\s+(?:(\d+)\s+)?([\d.]+)\s+(GA|OZ|LB|QT|PT)\s+(\d+)\s+(.*)$', s)
        if m:
            rows.append({'line': int(m.group(1)), 'reg_no': m.group(2), 'product': m.group(3),
                         'n_applications': m.group(4) or '', 'amount': m.group(5), 'unit': m.group(6),
                         'commodity_code': m.group(7), 'commodity': m.group(8)})
        elif rows:
            rows[-1]['product'] += ' ' + s
        else:
            raise ValueError('unparsed line: ' + s)
    for x in rows:
        # "SPREADER 90": the trailing 90 is part of the product name, not an application count.
        if x['product'] == 'SPREADER' and x['n_applications'] == '90':
            x['product'], x['n_applications'] = 'SPREADER 90', ''
    return {
        'permit': hm.group(1) if hm else '',
        'month': f'{int(hm.group(3)):04d}-{int(hm.group(2)):02d}' if hm else '',
        'total_applications': (hm.group(4) or '') if hm else '',
        'report_status': st.group(1).strip() if st else '',
        'submittal_status': sub.group(1).strip() if sub else '',
        'document_no': doc.group(1) if doc else '',
    }, rows


def parse_audit(p):
    rows, fy = [], ''
    for line in text(p).splitlines():
        h = re.match(r'\s*(\d{4})\s+FISCAL YEAR', line)
        if h:
            fy = h.group(1)
        m = re.match(r'\s+(\d\d/\d\d/\d{4})\s+(\d+)\s+(\d+)\s+(.*?)\s+([\d.,-]+)\s*(.*)$', line)
        if m:
            d = m.group(1)
            rows.append({'fiscal_year': fy, 'date': f'{d[6:]}-{d[:2]}-{d[3:5]}', 'division': m.group(2),
                         'activity_code': m.group(3), 'activity': m.group(4).strip(),
                         'reg_hours': m.group(5).replace(',', ''), 'road_code': m.group(6).strip()})
    return rows


def count(it):
    d = {}
    for x in it:
        d[x] = d.get(x, 0) + 1
    return dict(sorted(d.items()))


def write(path, rows):
    with open(path, 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()), lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    root = find_root(sys.argv[1])
    os.makedirs(OUT, exist_ok=True)
    files = []
    for r, _, fs in os.walk(root):
        for f in fs:
            if f.lower().endswith('.pdf'):
                p = os.path.join(r, f)
                files.append((os.path.relpath(p, root), p))
    files.sort()
    inv, msp, heads, audit = [], [], [], []
    tc = 0
    for rel, p in files:
        g = group_of(rel)
        t = text(p)
        c = len(re.sub(r'\s', '', t))
        row = {'folder': os.path.dirname(rel), 'file': os.path.basename(rel), 'group': g,
               'date_from_name': '', 'pages': pages(p), 'text_layer': 'yes' if c >= 300 else 'no (scan)',
               'bytes': os.path.getsize(p), 'sha256': sha256(p)}
        if g in ('timecards_daily_logs', 'inventory_count'):
            tc += 1
            fy = rel.split('/')[1].split()[0]
            row['file'] = f'timecard file {tc:03d}'
            row['date_from_name'] = timecard_date(os.path.basename(rel), fy) if g == 'timecards_daily_logs' else ''
        inv.append(row)
        if g == 'monthly_summary_reports':
            h, lines = parse_mspur(p)
            h = {'file': os.path.basename(rel), **h}
            heads.append(h)
            for x in lines:
                msp.append({'file': h['file'], 'month': h['month'], 'permit': h['permit'],
                            'report_status': h['report_status'], 'submittal_status': h['submittal_status'], **x})
        if g == 'timecard_audit_trail':
            audit = parse_audit(p)
    heads.sort(key=lambda h: h['month'])
    msp.sort(key=lambda x: (x['month'], x['line']))
    overlap = []
    for h in heads:
        m = h['month']
        lines = [x for x in msp if x['month'] == m]
        if m in PUR_MONTHS:
            cls = 'overlap: same monthly summary already on the site as PUR rows for this operator'
        elif m[:4] >= '2026':
            cls = 'not on site: 2026 month, site PUR ends 2025; county-level rights-of-way total, no location'
        else:
            cls = 'no PUR rows for this operator in this month'
        overlap.append({'file': h['file'], 'month': m, 'report_status': h['report_status'],
                        'submittal_status': h['submittal_status'], 'product_lines': len(lines),
                        'products': '; '.join(x['product'] for x in lines), 'classification': cls})
    write(os.path.join(OUT, 'glenn-pw-file-inventory.csv'), inv)
    write(os.path.join(OUT, 'glenn-pw-mspur-monthly-lines.csv'), msp)
    write(os.path.join(OUT, 'glenn-pw-mspur-pur-overlap.csv'), overlap)
    write(os.path.join(OUT, 'glenn-pw-timecard-audit-trail.csv'), audit)
    groups = {}
    for x in inv:
        g = groups.setdefault(x['group'], {'files': 0, 'pages': 0, 'scans': 0})
        g['files'] += 1
        g['pages'] += int(x['pages'] or 0)
        g['scans'] += x['text_layer'] != 'yes'
    spray = [a for a in audit if a['activity'] == 'WEED CONTROL SPRAYING']
    summary = {
        'request': 'Glenn County Public Works Agency roadside herbicide application records, 2020-present',
        'request_row': 'glenn-pw-roadside',
        'received': '2026-12-22',
        'archive_sha256': ZIP_SHA256,
        'files': len(inv),
        'pages': sum(int(x['pages'] or 0) for x in inv),
        'groups': groups,
        'mspur_reports': len(heads),
        'mspur_product_lines': len(msp),
        'mspur_months': [h['month'] for h in heads],
        'mspur_overlap': count(o['classification'].split(':')[0] for o in overlap),
        'audit_trail_rows': len(audit),
        'audit_trail_date_range': [min(a['date'] for a in audit), max(a['date'] for a in audit)] if audit else [],
        'audit_trail_by_activity': count(a['activity'] for a in audit),
        'audit_trail_spray_rows_with_road_code': sum(1 for a in spray if a['road_code']),
        'audit_trail_spray_rows_without_road_code': sum(1 for a in spray if not a['road_code']),
        'audit_trail_distinct_road_codes': len({a['road_code'] for a in audit if a['road_code']}),
        'loaded_rows': 0,
        'status': 'received, not loaded',
    }
    with open(os.path.join(OUT, 'normalize_summary.json'), 'w') as fh:
        json.dump(summary, fh, indent=2)
        fh.write('\n')
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
