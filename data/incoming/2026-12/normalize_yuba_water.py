#!/usr/bin/env python3
"""Yuba Water Agency: herbicide records released 2026-12-15 (work orders, county monthly use
reports, 2026 recommendation, Lake Francis Notice of Exemption).

Inputs (raw folder, kept out of the repo):
  * 8 HTML work-order reports from the agency's maintenance system, covering 7 orders
    (two files are the same Narrows 2 order, printed a minute apart; deduplicated by order number);
  * 4 PDFs of "MSPUR Non-Ag, Non-Prod Ag Monthly Report" forms: Yuba County 2025 (4 reports),
    Yuba County 2026 (4), Nevada County May 2025 (1), Nevada County 2026 (2);
  * 2 PDFs named as 2026 herbicide recommendations; both hold the same "Bare Ground Herbicide
    Treatment" recommendation (identical text and rendered pages), so one is kept;
  * 1 PDF Notice of Exemption (Lake Francis Vegetation Management Herbicide Treatment), 4 pages,
    scanned; only the form fields that are not personal are kept.

Outputs (data/incoming/2026-12/yuba-water/):
  yuba-water-monthly-use-2025-2026.csv   one row per product line of the monthly reports
  yuba-water-work-orders.csv            one row per work order (7)
  yuba-water-work-order-tasks.csv       one row per work-order task
  yuba-water-work-order-labor-days.csv  one row per work order x labor date, crew names removed
  yuba-water-recommendation-2026.csv    product lines of the 2026 bare-ground recommendation
  yuba-water-recommendation-sites.csv   planned acres by site from the recommendation
  yuba-water-ceqa-notices.csv           one row: Lake Francis Notice of Exemption
  normalize_summary.json

Privacy, removed before anything is written:
  * work orders: crew names in the labor table, staff initials on task rows, staff usernames in
    the labor report notes (the notes themselves are dropped);
  * recommendation: the pesticide adviser's name, license number, cell number and employer address;
  * Notice of Exemption: county clerk and deputy clerk names in the filing stamp and on the fee
    receipt, the lead-agency contact person and phone, signature, and all mailing addresses;
  * monthly reports: operator address (the operator name, an agency site or the agency, is kept
    as in other monthly summaries).
Every written cell is checked for emails, phone numbers and street addresses.

Not in the delivery: the work orders say "See attachment for herbicides and quantities"; those
attachments were not included, so the work orders carry no product or quantity, and none is inferred.
Nothing is geocoded. Nothing is loaded.

Usage (from the repo root):
    python data/incoming/2026-12/normalize_yuba_water.py <raw folder>
"""
import os, sys, re, csv, json, glob, html, hashlib, subprocess, collections
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'yuba-water')

MONTHLY = ['Yuba County Spray Reports 2025.pdf', 'Yuba County Spray Reports 2026.pdf',
           'Nevada County Spray Report 05-2025.pdf', 'Nevada County Spray Reports 2026.pdf']
RECS = ['Bareground Herbicide Recommendation 2026.pdf',
        'Broadleaf and Brush Control Herbicide Recommendation 2026.pdf']
NOE = '20260721_Notice_of_Exemption.pdf'

EMAIL = re.compile(r'[\w.+-]+@[\w-]+\.[\w.]+')
PHONE = re.compile(r'\(?\b\d{3}\)?[-. ]\d{3}[-. ]\d{4}\b')
STREET = re.compile(r'\b\d{1,6}\s+(?:[NSEW]\.?\s+)?(?:[A-Z][A-Za-z]*\s+){0,3}'
                    r'(?:Street|St|Avenue|Ave|Road|Rd|Drive|Dr|Lane|Ln|Boulevard|Blvd|Way|Court|Ct)\b\.?', re.I)
# Crew names, staff usernames and other personal names are removed by structure (labor names and
# initials are never read into an output; labor report notes are dropped). The outputs are also
# checked offline against the names in the raw files before commit.

LINE = re.compile(r'^\s*(\d{1,2})\s+(\d[\dA-Z-]+)\s+(.+?)\s{2,}(?:(\d+)\s+)?([\d.]+)\s+(QT|OZ|PT|GA|LB|GR)\s+(\d+)\s+(.+?)\s*$')


def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


def pdftext(path):
    return subprocess.run(['pdftotext', '-layout', path, '-'], capture_output=True, text=True, check=True).stdout


def iso(d):
    m = re.match(r'^(\d{1,2})/(\d{1,2})/(\d{4})', d or '')
    return f'{m.group(3)}-{int(m.group(1)):02d}-{int(m.group(2)):02d}' if m else ''


def write(name, rows, cols=None):
    cols = cols or list(rows[0])
    for r in rows:
        for k, v in r.items():
            v = str(v)
            for rx in (EMAIL, PHONE, STREET):
                assert not rx.search(v), (name, k, rx.pattern)
    with open(os.path.join(OUT, name), 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, cols, lineterminator='\n'); w.writeheader(); w.writerows(rows)


# ---------------------------------------------------------------- monthly reports
def monthly(raw, summary):
    rows, reports = [], []
    for fn in MONTHLY:
        txt = pdftext(os.path.join(raw, fn))
        for page in txt.split('\f'):
            if 'Document #' not in page:
                continue
            L = page.splitlines()
            doc = next(L[i + 1].strip() for i, l in enumerate(L) if l.strip() == 'Document #')
            hi = next(i for i, l in enumerate(L) if l.strip().startswith('License #'))
            hv = next(l for l in L[hi + 1:hi + 4] if re.search(r'\d+/\d{4}', l))
            m = re.search(r'^\s*(\S+)\s+(\d{7})\s+(\d{2})\s+(.+?)\s+(\d{1,2})/(\d{4})\s*(\d*)\s*$', hv)
            assert m, hv
            permit, ccode = m.group(2), m.group(3)
            month = f'{m.group(6)}-{int(m.group(5)):02d}-01'
            oi = next(i for i, l in enumerate(L) if l.strip().startswith('Operator Name'))
            opname = ' '.join(L[oi + 1].split('  ')[0].split()).upper()
            status = next((l.split(':', 1)[1].strip() for l in L if l.strip().startswith('Report Status:')), '')
            sub = next((l.split(':', 1)[1].strip() for l in L if l.strip().startswith('Submittal Status:')), '')
            start = next(i for i, l in enumerate(L) if l.strip().startswith('Line '))
            got = []
            for i in range(start + 1, len(L)):
                l = L[i]
                mm = LINE.match(l)
                if mm:
                    got.append(dict(line=int(mm.group(1)), epa_reg_no=mm.group(2), product=mm.group(3).strip(),
                                    n_appl=mm.group(4) or '', quantity_used=mm.group(5), quantity_units=mm.group(6),
                                    commodity_code=mm.group(7), commodity=mm.group(8).strip()))
                elif got and l.strip() and l.startswith(' ' * 20) and not re.search(r'\d', l) \
                        and 'MSPUR' not in l:
                    got[-1]['product'] += ' ' + l.strip()
            county = {'58': 'Yuba', '29': 'Nevada'}[ccode]
            reports.append(dict(document_no=doc, county=county, month_year=month, lines=len(got),
                                total_applications_reported=m.group(7), source_file=fn))
            for g in got:
                rows.append(dict(document_no=doc, report_month=month, report_county=county,
                                 county_code=ccode, permit_no=permit, operator_name=opname,
                                 **g, report_status_printed=status, submittal_status=sub,
                                 source_file=fn))
    rows.sort(key=lambda r: (r['report_month'], r['county_code'], r['line']))
    docs = [r['document_no'] for r in reports]
    assert len(docs) == len(set(docs)), 'duplicate monthly report'
    write('yuba-water-monthly-use-2025-2026.csv', rows)
    summary['monthly_reports'] = dict(
        reports=len(reports), product_lines=len(rows),
        by_county_month={f"{r['county']} {r['month_year'][:7]}": r['lines'] for r in
                         sorted(reports, key=lambda r: (r['month_year'], r['county']))},
        total_applications_column='blank on every report',
        area_treated_column='blank on every report',
        months_sorted=sorted({r['month_year'][:7] for r in reports}),
        products=dict(collections.Counter(r['product'] for r in rows).most_common()))
    return rows


# ---------------------------------------------------------------- work orders
class WO(HTMLParser):
    def __init__(s):
        super().__init__(); s.rows = []; s.row = None; s.cell = None; s.text = []; s.attach = None
    def handle_starttag(s, t, a):
        if t == 'tr':
            if s.row is not None: s.rows.append(s.row)   # source leaves <tr> unclosed
            s.row = []
        elif t in ('td', 'th'): s.cell = []
        elif t == 'img' and s.cell is not None:
            src = dict(a).get('src', '')
            if 'checkbox_checked' in src: s.cell.append(' [X] ')
            elif 'checkbox_notchecked' in src: s.cell.append(' [ ] ')
    def handle_endtag(s, t):
        if t in ('td', 'th') and s.cell is not None and s.row is not None:
            s.row.append(' '.join(''.join(s.cell).replace('\xa0', ' ').split())); s.cell = None
        elif t == 'tr' and s.row is not None:
            s.rows.append(s.row); s.row = None
    def handle_data(s, d):
        if s.cell is not None: s.cell.append(d)
        s.text.append(d)


def parse_wo(path):
    p = WO(); p.feed(open(path, encoding='utf-8', errors='replace').read())
    T = ' '.join(' '.join(p.text).split())
    wo = {}
    wo['work_order'] = re.search(r'Work Order (\d+)', T).group(1)
    wo['status'] = re.search(r'Work Order \d+\s+\w+\s+(Issued / Finalized|[\w /]+?)\s+Sent', T).group(1)
    def field(label, nxt):
        m = re.search(re.escape(label) + r'\s*(.*?)\s*' + nxt, T)
        return m.group(1).strip() if m else ''
    wo['requested'] = iso(field('Requested:', 'Phone:'))
    wo['last_pm'] = iso(field('Last PM:', 'Target:'))
    wo['target'] = iso(field('Target:', 'Priority/Type:'))
    wo['account'] = field('Account:', r'\s')
    m = re.search(r'Account:\s*\S+\s+(.*?)\s+Civil', T)
    wo['facility'] = m.group(1) if m else ''
    wo['reason'] = field('Reason:', 'Special Instructions:')
    wo['special_instructions'] = field('Special Instructions:', r'(Attach|Tasks)')
    # attachment checkbox
    att = None
    for r in p.rows:
        j = ' '.join(r)
        if 'Attach' in j and '[' in j:
            att = '[X]' in j
    wo['attachment_marked'] = '' if att is None else int(att)
    wo['completed'] = ''
    tasks, labor = [], []
    section = ''
    mode = None
    completed = ''
    for i, r in enumerate(p.rows):
        cells = [c for c in r if c]
        j = ' | '.join(cells)
        if len(r) == 1 and cells:
            if cells[0] in ('Herbicide Tasks', 'Mechanical Tasks', 'Spillway Inspection'):
                section = cells[0]
            continue
        if len(r) >= 9 and re.match(r'^\d+$', r[0]):
            flags = r[-3:]
            tasks.append(dict(task_no=int(r[0]), task_group=section, description=r[1],
                              failed=int('[X]' in r[-3]), not_applicable=int('[X]' in r[-2]),
                              complete=int('[X]' in r[-1])))
            continue
        if cells[:2] == ['Labor', 'Work Date']:
            mode = 'labor'; continue
        if cells and cells[0] == 'Labor Report':
            mode = None; continue
        if mode == 'labor' and len(cells) >= 3 and re.match(r'\d+/\d+/\d{4}$', cells[1]):
            labor.append(dict(work_date=iso(cells[1]), reg_hrs=cells[2], ot_hrs=cells[3] if len(cells) > 3 else '0',
                              other_hrs=cells[4] if len(cells) > 4 else '0'))
        if cells and cells[0] == 'Completed:':
            completed = iso(cells[1]) if len(cells) > 1 else ''
    wo['completed'] = completed
    return wo, tasks, labor


def work_orders(raw, summary):
    files = sorted(glob.glob(os.path.join(raw, 'RPT-*-WORKORDERNOGROUPS-*.HTM')))
    by_no = collections.OrderedDict()
    dupes = []
    for f in files:
        wo, tasks, labor = parse_wo(f)
        key = wo['work_order']
        sig = json.dumps([wo, tasks, labor], sort_keys=True)
        if key in by_no:
            assert by_no[key][3] == sig, f'work order {key} differs between files'
            dupes.append(os.path.basename(f)); continue
        by_no[key] = (wo, tasks, labor, sig, os.path.basename(f))
    orders, trows, lrows = [], [], []
    for key in sorted(by_no):
        wo, tasks, labor, _, src = by_no[key]
        days = collections.OrderedDict()
        for l in labor:
            d = days.setdefault(l['work_date'], dict(entries=0, reg=0.0, ot=0.0, other=0.0))
            d['entries'] += 1
            d['reg'] += float(l['reg_hrs'] or 0); d['ot'] += float(l['ot_hrs'] or 0); d['other'] += float(l['other_hrs'] or 0)
        herb = [t for t in tasks if t['task_group'] == 'Herbicide Tasks']
        orders.append(dict(
            work_order=key, facility=wo['facility'], account=wo['account'], reason=wo['reason'],
            status=wo['status'], requested_date=wo['requested'], last_pm_date=wo['last_pm'],
            target_date=wo['target'], completed_date=wo['completed'],
            special_instructions=wo['special_instructions'],
            herbicide_attachment_referenced=int('attachment for herbicides' in wo['special_instructions'].lower()),
            attachment_marked=wo['attachment_marked'],
            herbicide_attachment_included=0,
            tasks=len(tasks), herbicide_tasks=len(herb),
            tasks_complete=sum(t['complete'] for t in tasks),
            tasks_not_applicable=sum(t['not_applicable'] for t in tasks),
            tasks_failed=sum(t['failed'] for t in tasks),
            labor_first_date=min(days) if days else '', labor_last_date=max(days) if days else '',
            labor_days=len(days), labor_entries=len(labor),
            labor_reg_hours=f"{sum(d['reg'] for d in days.values()):g}",
            source_file=src))
        for t in tasks:
            desc = t['description']
            ac = re.search(r'([\d.,]+)\s+acres?\b', desc)
            trows.append(dict(work_order=key, facility=wo['facility'], task_no=t['task_no'],
                              task_group=t['task_group'], description=desc,
                              acres_stated=ac.group(1).replace(',', '') if ac else '',
                              failed=t['failed'], not_applicable=t['not_applicable'], complete=t['complete']))
        for d, v in days.items():
            lrows.append(dict(work_order=key, facility=wo['facility'], work_date=d, labor_entries=v['entries'],
                              reg_hours=f"{v['reg']:g}", ot_hours=f"{v['ot']:g}", other_hours=f"{v['other']:g}"))
    write('yuba-water-work-orders.csv', orders)
    write('yuba-water-work-order-tasks.csv', trows)
    write('yuba-water-work-order-labor-days.csv', lrows)
    summary['work_orders'] = dict(
        files=len(files), duplicate_files_skipped=dupes, orders=len(orders),
        order_numbers=[o['work_order'] for o in orders],
        facilities={o['work_order']: o['facility'] for o in orders},
        task_rows=len(trows), task_groups=dict(collections.Counter(t['task_group'] for t in trows)),
        tasks_not_applicable=sum(t['not_applicable'] for t in trows),
        labor_day_rows=len(lrows), labor_entries=sum(o['labor_entries'] for o in orders),
        labor_date_range=[min(r['work_date'] for r in lrows), max(r['work_date'] for r in lrows)],
        herbicide_attachment_referenced=sum(o['herbicide_attachment_referenced'] for o in orders),
        herbicide_attachments_included=0)
    return orders, trows, lrows


# ---------------------------------------------------------------- recommendation
def recommendation(raw, summary):
    texts = [pdftext(os.path.join(raw, f)) for f in RECS]
    same = texts[0] == texts[1]
    t = texts[0]
    L = t.splitlines()
    title = next(l.strip() for l in L if 'Herbicide Treatment' in l)
    issued = iso_short(re.search(r'Today.s Date:\s*(\d+/\d+/\d+)', t).group(1))
    expires = iso_short(re.search(r'Expires:\s*(\d+/\d+/\d+)', t).group(1))
    yuba_id = re.search(r'Operator ID Yuba County:\s*([\d-]+)', t).group(1)
    nev_id = re.search(r'Operator ID Nevada County:\s*([\d-]+)', t).group(1)
    acres = re.search(r'Acres Treated:\s*Up to ([\d.]+) acres', t).group(1)
    method = re.search(r'Application Method:\s*(.+)', t).group(1).strip()
    pls = re.findall(r'Portions of (M\d+N\d+E\d+) \((\w+) County\)', t)
    rows = []
    start = next(i for i, l in enumerate(L) if l.strip().startswith('Material'))
    for l in L[start + 1:]:
        if 'Hazards' in l:
            break
        m = re.match(r'^\s*(\S.*?)\s{2,}(\d+ oz)\s{2,}(.+?)\s*$', l)
        if m:
            rows.append(dict(material=m.group(1).strip(), rate_per_acre=m.group(2),
                             amount_per_200_gal_tank=m.group(3).strip()))
    for r in rows:
        r.update(recommendation=title, issued=issued, expires=expires, operator_id_yuba=yuba_id,
                 operator_id_nevada=nev_id, application_method=method, acres_planned_max=acres,
                 plss_sections='; '.join(f'{p} ({c})' for p, c in pls),
                 record_type='recommendation (planned), not an application record')
    sites = []
    for name, a in re.findall(r'•\s*(.+?)\s+[–-]\s+([\d.]+) acres?', t):
        sites.append(dict(site=name.strip(), acres_planned=a, recommendation=title, issued=issued))
    tot = sum(float(s['acres_planned']) for s in sites)
    write('yuba-water-recommendation-2026.csv', rows)
    write('yuba-water-recommendation-sites.csv', sites)
    summary['recommendation'] = dict(
        files=len(RECS), files_identical_text=same, kept=1, product_lines=len(rows), site_rows=len(sites),
        site_acres_sum=tot, acres_planned_max=float(acres), issued=issued, expires=expires,
        note='both files are titled "Bare Ground Herbicide Treatment" in their text; the file named for '
             'broadleaf and brush control does not contain a different recommendation')


def iso_short(d):
    m = re.match(r'^(\d{1,2})/(\d{1,2})/(\d{2})$', d)
    return f'20{m.group(3)}-{int(m.group(1)):02d}-{int(m.group(2)):02d}' if m else d


# ---------------------------------------------------------------- notice of exemption
def noe(raw, summary):
    t = pdftext(os.path.join(raw, NOE))
    title = re.search(r'Project Title:\s*(.+?)(?:\s{2,}|$)', t, re.M).group(1).strip()
    apn = re.search(r'APN:\s*([\d-]+)', t).group(1)
    filed = re.search(r'\b(JAN|FEB|MAR|APR|MAY|JUN|JUL|AUG|SEP|OCT|NOV|DEC)\s+(\d{1,2})\s+(\d{4})\b', t)
    months = 'JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC'.split()
    filed_iso = f'{filed.group(3)}-{months.index(filed.group(1)) + 1:02d}-{int(filed.group(2)):02d}'
    rcpt = re.search(r'RECEIPT NUMBER:\s*\n?\s*(\d+ - \d+ - \d+)', t)
    dnum = re.search(r'DOCUMENT NUMBER\s*\n.*?(20\d\d FG-\d+)', t) or re.search(r'(20\d\dFG-\d+)', t)
    sg = re.search(r'Signature:.*?Date:\s*(\d)[/1]?(\d{1,2})/(\d{2})\b', t)
    signed = f'20{sg.group(3)}-{int(sg.group(1)):02d}-{int(sg.group(2)):02d}' if sg else ''
    assert signed == '2026-07-22', signed   # checked against the page image
    desc = ('Maintenance herbicide treatment using ground-based backpack sprayers to control invasive broom '
            'species and other target vegetation within previously managed vegetation management areas.')
    row = dict(notice='Notice of Exemption', project_title=title, lead_agency='Yuba County Water Agency',
               project_location='Yuba County Water Agency lands surrounding Lake Francis, unincorporated Yuba County',
               apn=apn, exemption_basis='Statutory exemption, Public Resources Code section 21085 (as printed on the form)',
               description=desc, county_filed_date=filed_iso, signed_date=signed,
               cdfw_receipt_no=(' '.join(rcpt.group(1).split()) if rcpt else ''),
               cdfw_document_no=(dnum.group(1).replace(' ', '') if dnum else ''),
               products_named='none', quantities_named='none',
               pages=4, notes='page 2 is a map figure (2026 Lake Francis Spray Areas); not digitized')
    write('yuba-water-ceqa-notices.csv', [row])
    summary['noe'] = dict(rows=1, county_filed_date=filed_iso, signed_date=signed, apn=apn)


def main(raw):
    os.makedirs(OUT, exist_ok=True)
    summary = collections.OrderedDict()
    summary['sources'] = {os.path.basename(p): sha(p) for p in sorted(glob.glob(os.path.join(raw, '*')))}
    monthly(raw, summary)
    work_orders(raw, summary)
    recommendation(raw, summary)
    noe(raw, summary)
    summary['privacy_removed'] = [
        'work orders: crew names (labor table), staff initials (task rows), staff usernames and labor report notes',
        'recommendation: adviser name, license number, cell number, employer address; operator street address',
        'Notice of Exemption: clerk and deputy clerk names, lead-agency contact person and phone, signature, mailing addresses',
        'monthly reports: operator address']
    summary['loaded'] = False
    json.dump(summary, open(os.path.join(OUT, 'normalize_summary.json'), 'w'), indent=1)
    print(json.dumps({k: v for k, v in summary.items() if k != 'sources'}, indent=1))


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(f'usage: python {os.path.basename(sys.argv[0])} <raw folder>')
    main(sys.argv[1])
