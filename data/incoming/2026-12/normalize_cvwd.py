#!/usr/bin/env python3
"""Coachella Valley Water District (CVWD) public-records release: inventory and machine-readable parts.

The release (request 26-692, received 2026-12-14/15) is 113 PDFs, 102 unique by content, 2,118 pages.
Only six manufacturer label PDFs, one REI reference and three adjuvant/product labels carry a text layer;
everything else is a scan of handwritten spray sheets and is NOT transcribed here.

What this script writes (all under data/incoming/2026-12/cvwd/):
  cvwd-document-inventory.csv       one row per delivered file: group, period, pages, text layer, duplicate-of
  cvwd-label-products.csv           product labels with a text layer: product, registrant, registration no. as printed
  cvwd-program-procurement.csv      hand-keyed from the scanned 2026 Pesticide Safety Program (see README)
  cvwd-page-types.csv               (--classify only) per-page type from sampled OCR keywords; no page text is stored
  normalize_summary.json

Dropped on purpose: manufacturer and emergency phone numbers and addresses on the labels, the program's
administrator and approver names, handwritten applicator signatures and operator names on the sheets, truck and
work-order numbers. Raw PDFs stay out of the repo.

Usage (from the repo root):
    python data/incoming/2026-12/normalize_cvwd.py <raw folder> [--classify [--cache <dir>]]
Needs poppler (pdfinfo, pdftotext) and, for --classify, pdftoppm and tesseract.
"""
import os, sys, re, csv, json, hashlib, subprocess, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'cvwd')

LABELS = {
    # file number, leading zeros dropped -> (product as titled on the file, registrant as printed on the label, kind)
    '1': ('AquaMaster herbicide', 'Bayer CropScience', 'herbicide'),
    '2': ('Ecomazapyr 2 SL', 'Alligare', 'herbicide'),
    '3': ('Tri-Fol', 'Wilbur-Ellis', 'adjuvant (buffering/acidifying agent)'),
    '110': ('Denali', 'Wilbur-Ellis', 'adjuvant (non-ionic surfactant, buffer, acidifier)'),
    '111': ('R-11 Spreader-Activator', 'Wilbur-Ellis', 'adjuvant (spreader-activator)'),
    '113': ('Roundup Custom for Aquatic and Terrestrial Use', 'Bayer CropScience', 'herbicide'),
}
# Active ingredient statements, only where the label text shows one (checked against the text layer below)
ACTIVE = {
    '1': ('glyphosate (isopropylamine salt)', r'53\s?\.?8\s?%'),
    '113': ('glyphosate (isopropylamine salt)', r'53\s?\.?8\s?%'),
    '2': ('imazapyr (isopropylamine salt)', r'27\s?\.?8\s?%'),
}
# Hand-keyed from the scanned program text (pages 7-8), visually checked against the page image.
# "Historical procurement" per the program, i.e. purchases, not applications.
PROGRAM_PROCUREMENT = [
    (2021, 'Alligare', 35.0), (2021, 'Denali', 20.0),
    (2022, 'Alligare', 42.5), (2022, 'Denali', 25.0),
    (2024, 'Alligare', 27.5), (2024, 'Denali', 17.5), (2024, 'Trifol', 2.0),
]
# Undated 'Document_<timestamp>' scans: period read by eye from the handwritten date on the first sheet of each file
# (a sample of one sheet per file; later sheets in the same file were not checked). Medium confidence.
INFERRED_PERIOD = {'77': '2025-03', '81': '2025-05', '82': '2025-06', '83': '2025-07', '84': '2025-08'}
PROGRAM_NO_PROCUREMENT = [2023]  # program prints "N/A" for 2023
PROGRAM_INVENTORY = ['R-11 Spreader-Activator', 'AquaMaster Herbicide', 'Round Up Custom for Aquatic Terrestrial Use',
                     'Trifol (non-herbicide buffering agent)', 'Denali (non-herbicide surfactant)', 'Ecomazapyr 2 SL',
                     'Zone Defense', 'Rodeo Herbicide', 'Talstar Professional Insecticide', 'Scimitar GC (RUP)']

MONTHLY = re.compile(r'^(\d+)\s+(\d{1,2})-(\d{4})(?:_\d)?\.pdf$')
BUNDLE = re.compile(r'^(\d+)\s+(\d{1,2})-(\d{4}) to (\d{1,2}) ?- ?(\d{4})\.pdf$')
DAY = re.compile(r'^(\d+)\s+(\d{1,2})-(\d{1,2})-(\d{2})\.pdf$')
FY = re.compile(r'^(\d+)\s+FY (\d{2}) Completed Irr\. Spray Sheets\.pdf$')
GROUNDS = re.compile(r'^(\d+)\s+5247 Grounds pesticide use(?: report)? (\d{4})(?:-(\d{4}))?\.pdf$')
SCANNAME = re.compile(r'^(\d+)\s+Document_\d{6}_\d{6}\.pdf$')


def sh(*a):
    return subprocess.run(a, capture_output=True, text=True).stdout


def classify_name(fn):
    """group, period_start, period_end (YYYY-MM, '' if the file name does not say)"""
    n = fn.split(' ', 1)[0].lstrip('0') or '0'
    if n in LABELS:
        return 'product_label', '', ''
    if n == '4':
        return 'program_policy_scan', '2026-05', '2026-05'
    if n == '112':
        return 'rei_reference', '', ''
    m = BUNDLE.match(fn)
    if m:
        return 'spray_sheets_monthly_scan', '%s-%02d' % (m.group(3), int(m.group(2))), '%s-%02d' % (m.group(5), int(m.group(4)))
    m = MONTHLY.match(fn)
    if m:
        p = '%s-%02d' % (m.group(3), int(m.group(2)))
        return 'spray_sheets_monthly_scan', p, p
    m = DAY.match(fn)
    if m:
        p = '20%s-%02d' % (m.group(4), int(m.group(2)))
        return 'spray_sheets_monthly_scan', p, p
    m = FY.match(fn)
    if m:
        return 'irrigation_spray_sheets_fiscal_year_scan', '', ''
    m = GROUNDS.match(fn)
    if m:
        y0, y1 = m.group(2), m.group(3) or m.group(2)
        return 'grounds_daily_use_reports_scan', y0 + '-01', y1 + '-12'
    if SCANNAME.match(fn):
        return 'spray_sheets_scan_undated_name', '', ''
    return 'other', '', ''


def main(raw, classify=False, cache=None):
    os.makedirs(OUT, exist_ok=True)
    # dated file names win over the 'Document_<timestamp>' copies when two files are byte-identical
    files = sorted((f for f in os.listdir(raw) if f.lower().endswith('.pdf')), key=lambda f: (bool(SCANNAME.match(f)), f))
    first = {}
    inv = []
    for f in files:
        p = os.path.join(raw, f)
        h = hashlib.sha256(open(p, 'rb').read()).hexdigest()
        info = sh('pdfinfo', p)
        pages = int(re.search(r'Pages:\s+(\d+)', info).group(1))
        txt = sh('pdftotext', '-layout', p, '-')
        chars = len(re.sub(r'\s', '', txt))
        group, ps, pe = classify_name(f)
        basis = 'file name' if ps else ''
        dn = f.split(' ', 1)[0].lstrip('0')
        if not ps and dn in INFERRED_PERIOD:
            ps = pe = INFERRED_PERIOD[dn]
            basis = 'first-sheet handwriting (visual, medium)'
        dup = first.get(h, '')
        first.setdefault(h, f.split(' ', 1)[0])
        inv.append({'doc_no': f.split(' ', 1)[0], 'file_name': f, 'sha256_12': h[:12], 'group': group,
                    'period_start': ps, 'period_end': pe, 'period_basis': basis, 'pages': pages,
                    'text_layer': 'yes' if chars > 200 else 'no', 'text_chars': chars,
                    'duplicate_of_doc_no': dup})
    inv.sort(key=lambda r: int(r['doc_no']))
    with open(os.path.join(OUT, 'cvwd-document-inventory.csv'), 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(inv[0]))
        w.writeheader(); w.writerows(inv)

    # product labels (text layer)
    prods = []
    for r in inv:
        n = r['doc_no'].lstrip('0')
        if n not in LABELS:
            continue
        name, registrant, kind = LABELS[n]
        t = sh('pdftotext', '-raw', os.path.join(raw, r['file_name']), '-')
        regs = sorted(set(re.sub(r'\s', '', m) for m in re.findall(r'Reg(?:istration|\.)?\s?No\s?\.?\s?:?\s?(\d{2,6}\s?-\s?\d{1,6}(?:-[0-9A-Z]{1,3})?)', t)))
        ai = ''
        if n in ACTIVE and re.search(ACTIVE[n][1], t):
            ai = ACTIVE[n][0]
        elif 'adjuvant' in kind:
            ai = 'none (adjuvant; principal functioning agents only)'
        prods.append({'doc_no': r['doc_no'], 'product': name, 'registrant': registrant, 'kind': kind,
                      'registration_numbers_as_printed': ';'.join(regs),
                      'active_ingredient_stated': ai,
                      'label_pages': r['pages'],
                      'confidence': 'high' if regs else 'low (no registration number found in text)'})
    with open(os.path.join(OUT, 'cvwd-label-products.csv'), 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(prods[0]))
        w.writeheader(); w.writerows(prods)

    with open(os.path.join(OUT, 'cvwd-program-procurement.csv'), 'w', newline='') as fh:
        w = csv.writer(fh)
        w.writerow(['year', 'product_as_written', 'gallons_procured', 'basis', 'confidence'])
        for y, p, g in PROGRAM_PROCUREMENT:
            w.writerow([y, p, g, 'program text: historical procurement (purchases, not applications)', 'high (typed text, checked against the page image)'])
        for y in PROGRAM_NO_PROCUREMENT:
            w.writerow([y, '(none)', '', 'program text: "N/A"', 'high'])

    uniq = [r for r in inv if not r['duplicate_of_doc_no']]
    summary = {
        'files': len(inv), 'unique_by_sha256': len(uniq), 'total_pages': sum(r['pages'] for r in inv),
        'unique_pages': sum(r['pages'] for r in uniq),
        'text_layer_unique_docs': sum(1 for r in uniq if r['text_layer'] == 'yes'),
        'scanned_unique_docs': sum(1 for r in uniq if r['text_layer'] == 'no'),
        'scanned_unique_pages': sum(r['pages'] for r in uniq if r['text_layer'] == 'no'),
        'duplicate_files': [r['doc_no'] for r in inv if r['duplicate_of_doc_no']],
        'label_products': len(prods), 'procurement_rows': len(PROGRAM_PROCUREMENT),
        'program_product_inventory': PROGRAM_INVENTORY,
        'by_group_unique': {},
    }
    for r in uniq:
        g = summary['by_group_unique'].setdefault(r['group'], {'docs': 0, 'pages': 0})
        g['docs'] += 1; g['pages'] += r['pages']

    if classify:
        rows, counts = classify_pages(raw, uniq, cache)
        with open(os.path.join(OUT, 'cvwd-page-types.csv'), 'w', newline='') as fh:
            w = csv.writer(fh)
            w.writerow(['doc_no', 'page', 'page_type'])
            w.writerows(rows)
        summary['page_types_unique_scanned'] = counts
    with open(os.path.join(OUT, 'normalize_summary.json'), 'w') as fh:
        json.dump(summary, fh, indent=1)
    print(json.dumps({k: v for k, v in summary.items() if k != 'program_product_inventory'}, indent=1))


def page_type(t):
    u = t.upper()
    if re.search(r'RULES\s*&\s*EQUIPMENT|FORMULA PER GALLONS|GALLONS\s+AQUAMASTER', u):
        return 'spray_sheet'
    if 'PESTICIDE DAILY USE' in u:
        return 'daily_use_report'
    if 'TELUS' in u or 'LABEL CENTER' in u:
        return 'label_database_printout'
    if len(re.sub(r'\W', '', t)) < 40:
        return 'blank_or_unreadable'
    if 'PESTICIDE SAFETY PROGRAM' in u or 'HR-SAFETY' in u or 'SAFETY DATA SHEET' in u:
        return 'program_text'
    return 'other'


def classify_pages(raw, uniq, cache):
    """OCR every page of the unique scanned PDFs at 130 dpi and keep only a page-type label (no OCR text is kept in the repo)."""
    env = dict(os.environ, OMP_THREAD_LIMIT='1')
    cache = cache or os.path.join(tempfile.gettempdir(), 'cvwd_ocr_cache')
    os.makedirs(cache, exist_ok=True)
    from concurrent.futures import ThreadPoolExecutor
    jobs = []
    for r in uniq:
        if r['text_layer'] == 'yes':
            continue
        for p in range(1, r['pages'] + 1):
            jobs.append((r, p))

    def one(j):
        r, p = j
        out = os.path.join(cache, '%s-%03d.txt' % (r['doc_no'], p))
        if not os.path.exists(out):
            base = os.path.join(cache, 'tmp-%s-%d' % (r['doc_no'], p))
            subprocess.run(['pdftoppm', '-r', '130', '-gray', '-png', '-f', str(p), '-l', str(p), os.path.join(raw, r['file_name']), base], env=env)
            img = next(os.path.join(cache, x) for x in os.listdir(cache) if x.startswith('tmp-%s-%d' % (r['doc_no'], p)) and x.endswith('.png'))
            res = subprocess.run(['tesseract', img, '-', '--psm', '4'], capture_output=True, text=True, env=env)
            open(out, 'w').write(res.stdout)
            os.remove(img)
        return (r['doc_no'], p, page_type(open(out).read()))
    with ThreadPoolExecutor(6) as ex:
        rows = list(ex.map(one, jobs))
    counts = {}
    for _, _, t in rows:
        counts[t] = counts.get(t, 0) + 1
    return rows, counts


if __name__ == '__main__':
    args = [a for a in sys.argv[1:]]
    cache = None
    if '--cache' in args:
        i = args.index('--cache'); cache = args[i + 1]; del args[i:i + 2]
    classify = '--classify' in args
    args = [a for a in args if a != '--classify']
    main(args[0], classify, cache)
