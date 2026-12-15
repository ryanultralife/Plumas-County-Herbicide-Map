#!/usr/bin/env python3
"""Shasta County Agricultural Commissioner: permitted sites (operator-ID and restricted-material
permits, 2020-2026) from a text PDF, and notices of intent (NOIs) from a CalAgPermits workbook.

Inputs (one raw folder): the NOI workbook (sheet NoticeOfIntent) and the permit-site PDF, a
text PDF printed from a CalAgPermits permit/site report (no OCR needed; read with pdftotext
from poppler, which must be on PATH). The PDF rows are one per permit, year and site:
Permit Type, Permit Number, Permit Year, Operator, Site-ID, Location Narrative, Site Name,
Size, Units, GIS Acres, M, T, R, S.

Personal contact and free-text columns are dropped before anything is written (see CONTACT in
calagpermits_common.py plus the PDF's Location Narrative and Site Name, which hold street
addresses, parcel numbers and landowner names). The workbook's settings sheet and the report
header on PDF page 1 name the county user who ran the export; they are read only to withhold
any permittee name that matches that user, and are never written. Stray emails, phone numbers
and street addresses in kept columns are blanked. Operator (permittee) names are kept, as in
normalize_calaveras.py. The raw files are git-ignored and stay off-repo; this script is the
reproducible record.

Usage (from the repo root):
    python data/incoming/2026-12/normalize_shasta.py <raw folder>
"""
import os, re, sys, csv, io, json, glob, subprocess, collections
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import openpyxl
import calagpermits_common as C

OUT_DIR = os.path.join(HERE, 'shasta')
ROSTER = os.path.join(HERE, 'shasta-2020-2026.csv')

START = re.compile(r'^(RMP|Op-Id)\s+(\S+)\s+(\d{4})\s*')
UNITS = 'ACRES|SQUARE FEET|TONS|MISCELLANEOUS(?: UNITS)?'
NUM = r'\d[\d,]*(?:\.\d+)?'
TAIL = re.compile(r'(?:(' + NUM + r')\s*(' + UNITS + r')\s*)?(' + NUM + r')?\s+(M|H|S)\s+(\d+[NS])\s+(\d+[EW])\s+(\d+)\s*$')
IDTAIL = re.compile(r'^(.*?)\s?((?:\d{2,5}[Xx]\w+|[Xx]\d+|(?<=[A-Za-z.])\d{5,}[A-Za-z]?))$')   # site id run into a long operator name
FIELD = re.compile(r'\S(?: ?\S)*')                               # fields are 2+ spaces apart
SITE_HDR = ['Permit Type', 'Permit Number', 'Permit Year', 'Operator', 'Site-ID', 'Size', 'Units',
            'GIS Acres', 'M', 'T', 'R', 'S', 'Pdf Page']


def pdf_text(path):
    return subprocess.run(['pdftotext', '-layout', path, '-'], check=True, capture_output=True,
                          text=True, encoding='utf-8').stdout


def parse_pdf(path):
    txt = pdf_text(path)
    pages = txt.split('\f')
    cut = [i for i, p in enumerate(pages) if p.lstrip().startswith('Redaction Log')]
    redaction_pages = len(cut)
    if cut:
        pages = pages[:cut[0]]
    header_user = re.search(r'User:\s*(.+)', pages[0]).group(1).strip() if re.search(r'User:\s*(.+)', pages[0]) else ''
    total_rows = re.search(r'Total Rows:\s*([\d,]+)', pages[0])
    declared = int(total_rows.group(1).replace(',', '')) if total_rows else None
    rows, unparsed = [], []
    nsplit = nblank_id = nglued = 0
    for pno, pg in enumerate(pages, 1):
        lines = pg.split('\n')
        idx = [k for k, l in enumerate(lines) if START.match(l)]
        if not idx:
            continue
        # modal start column of the Site-ID field on this page
        starts = collections.Counter()
        for k in idx:
            m = START.match(lines[k]); rest = lines[k][m.end():]
            fs = [(x.start() + m.end(), x.group()) for x in FIELD.finditer(rest)]
            if len(fs) > 1:
                starts[fs[1][0]] += 1
        mode = starts.most_common(1)[0][0] if starts else None
        for a, k in enumerate(idx):
            block = lines[k:(idx[a + 1] if a + 1 < len(idx) else len(lines))]
            first = block[0]
            m = START.match(first)
            tail = tline = None
            for bl in block:
                tail = TAIL.search(bl)
                if tail:
                    tline = bl; break
            if not tail:
                unparsed.append((pno, ' '.join(first.split())[:60]))
                continue
            t1 = TAIL.search(first)
            head = first[m.end():t1.start()] if t1 and t1.start() >= m.end() else first[m.end():]
            fs = [(x.start() + m.end(), x.group()) for x in FIELD.finditer(head)]
            op = fs[0][1] if fs else ''
            sid = ''
            mm = IDTAIL.match(op)
            if mm and mm.group(1) and (len(fs) == 1 or (mode is not None and abs(fs[1][0] - mode) > 1)):
                op, sid = mm.group(1).strip(), mm.group(2); nsplit += 1      # id run into a long operator name
            elif len(fs) > 1:
                if mode is not None and abs(fs[1][0] - mode) > 1:
                    nblank_id += 1       # field two is a narrative or site name: Site-ID is blank
                else:
                    sid = fs[1][1]
            elif len(block) > 1:             # operator name wrapped; Site-ID starts the next line
                for bl in block[1:]:
                    f = [x.group() for x in FIELD.finditer(bl)]
                    if f:
                        sid = f[0]; break
            size = (tail.group(1) or '').replace(',', '')
            unit = 'MISCELLANEOUS UNITS' if (tail.group(2) or '').startswith('MISCELLANEOUS') else (tail.group(2) or '')
            gis = (tail.group(3) or '').replace(',', '')
            if tail.group(1) and tail.start(1) > 0 and tline[tail.start(1) - 1] != ' ':
                nglued += 1
            rows.append([m.group(1), m.group(2), m.group(3), op, sid, size, unit, gis,
                         tail.group(4), tail.group(5), tail.group(6), tail.group(7), str(pno)])
    return rows, unparsed, dict(declared_total_rows=declared, redaction_log_pages=redaction_pages,
                                site_id_split_from_operator=nsplit, size_glued_to_preceding_text=nglued, site_id_blank_after_check=nblank_id), header_user


def main(raw):
    os.makedirs(OUT_DIR, exist_ok=True)
    pdf = glob.glob(os.path.join(raw, '*.pdf'))
    noi = [p for p in glob.glob(os.path.join(raw, '*.xlsx')) if 'NOI' in os.path.basename(p)]
    assert len(pdf) == 1 and len(noi) == 1, (pdf, noi)
    summary = {'county': 'Shasta', 'files': {}}

    # staff user (read only, never written): tokens used to withhold matching permittee names
    wb = openpyxl.load_workbook(noi[0], read_only=True, data_only=True)
    staff = set()
    if 'Search Criteria' in wb.sheetnames:
        for r in wb['Search Criteria'].iter_rows(values_only=True):
            if r and r[0] == 'User:' and r[1]:
                staff.add(str(r[1]).strip().upper())
    wb.close()

    rows, unparsed, pinfo, hdr_user = parse_pdf(pdf[0])
    if hdr_user:
        staff.update(t for t in re.split(r'\W+', hdr_user.upper()) if len(t) >= 4)
    staff = {s for s in staff if s}
    def is_staff(name):
        n = re.sub(r'[^A-Z]', '', (name or '').upper())
        words = set(re.split(r'\W+', (name or '').upper()))
        return any(s in words or (len(s) >= 6 and s in n) for s in staff)

    # permit sites
    hits = collections.Counter()
    with io.open(os.path.join(OUT_DIR, 'shasta-permit-sites.csv'), 'w', encoding='utf-8', newline='\n') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(SITE_HDR)
        nwith = 0
        for r in rows:
            if is_staff(r[3]):
                r = r[:3] + [''] + r[4:]; nwith += 1
            w.writerow([C.scrub(v, hits, h) for v, h in zip(r, SITE_HDR)])
    dupes = len(rows) - len({tuple(r[:12]) for r in rows})
    mappable = sum(1 for r in rows if r[8] and r[9] and r[10] and r[11])
    summary['files']['shasta-permit-sites.csv'] = {
        'source': 'permit-site PDF (text, pdftotext)', 'rows_declared_in_report_header': pinfo['declared_total_rows'],
        'rows_parsed': len(rows), 'rows_unparsed': len(unparsed), 'unparsed_sample': unparsed[:10],
        'rows_out': len(rows), 'by_permit_type': dict(collections.Counter(r[0] for r in rows)),
        'permits': len({r[1] for r in rows}), 'by_year': C.year_counts(SITE_HDR, rows, 'Permit Year'),
        'rows_with_full_PLSS': mappable, 'exact_duplicate_rows_in_kept_columns': dupes,
        'rows_blank_size': sum(1 for r in rows if not r[5]), 'rows_blank_gis_acres': sum(1 for r in rows if not r[7]), 'rows_blank_site_id': sum(1 for r in rows if not r[4]),
        'units': dict(collections.Counter(r[6] for r in rows)), 'names_withheld_rows': nwith,
        'columns_dropped': ['Location Narrative', 'Site Name'], 'scrubbed_cells': dict(hits), **pinfo}

    # NOIs
    nhdr, nrows = C.read_sheet(noi[0], 'NoticeOfIntent')
    pi, ni = nhdr.index('Permit #'), nhdr.index('Permitee')
    nwith2 = 0
    for r in nrows:
        if is_staff(r[ni]):
            r[ni] = ''; nwith2 += 1
    drop = C.CONTACT
    keep, n, nh = C.write_clean(nhdr, nrows, drop, os.path.join(OUT_DIR, 'shasta-notice-of-intent.csv'))
    ih = {h: i for i, h in enumerate(nhdr)}
    nmap = sum(1 for r in nrows if r[ih['Township']] and r[ih['Range']] and r[ih['Section']])
    ndup = len(nrows) - len({tuple(r[ih[h]] for h in keep) for r in nrows})
    summary['files']['shasta-notice-of-intent.csv'] = {
        'source_sheet': 'NoticeOfIntent', 'rows_in': len(nrows), 'rows_out': n,
        'columns_dropped': [h for h in nhdr if h in drop], 'columns_kept': len(keep), 'scrubbed_cells': nh,
        'permits': len({r[pi] for r in nrows if r[pi]}), 'by_year': C.year_counts(nhdr, nrows, 'Application Date'),
        'rows_with_full_PLSS': nmap, 'exact_duplicate_rows_in_kept_columns': ndup, 'names_withheld_rows': nwith2}

    # roster: one row per permit; sites first, NOI-only permits added; a name cut short by the
    # PDF column width is replaced by a longer variant of itself seen elsewhere for that permit
    sbest, sdrop = C.roster(SITE_HDR, rows, 'Permit Number', 'Operator', 'Permit Year', 'Permit Type', None)
    nbest, ndrop = C.roster(nhdr, nrows, 'Permit #', 'Permitee', 'Application Date', None, 'NOI permittee')
    names = collections.defaultdict(set)
    for r in rows:
        if r[3]: names[r[1]].add(r[3].strip().upper())
    for r in nrows:
        if r[ni]: names[r[pi].strip()].add(r[ni].strip().upper())
    merged = dict(sbest)
    for pn, b in nbest.items():
        merged.setdefault(pn, b)
    extended = 0
    for pn, b in merged.items():
        longer = sorted((x for x in names[pn] if x != b['name'] and x.startswith(b['name'] + ' ')), key=len)
        if longer and not C.pii_like(longer[-1]):
            b['name'] = longer[-1]; extended += 1
    staff_roster = [pn for pn, b in merged.items() if is_staff(b['name'])]
    for pn in staff_roster:
        del merged[pn]
    summary['roster'] = {'file': os.path.basename(ROSTER), **C.write_roster(merged, 'Shasta', ROSTER),
                         'from_permit_sites': len(sbest), 'added_from_nois_only': len(set(nbest) - set(sbest)),
                         'names_extended_from_truncated': extended, 'withheld_staff_match': len(staff_roster),
                         'dropped_test_ids': sdrop + ndrop,
                         'names_36_chars_or_more_possibly_cut': sum(1 for b in merged.values() if len(b['name']) >= 34)}
    json.dump(summary, open(os.path.join(OUT_DIR, 'normalize_summary.json'), 'w'), indent=1)
    print(json.dumps(summary, indent=1)[:6000])


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit('usage: python normalize_shasta.py <raw folder>')
    main(sys.argv[1])
