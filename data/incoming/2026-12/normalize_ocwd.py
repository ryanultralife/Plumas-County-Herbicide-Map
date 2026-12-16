#!/usr/bin/env python3
"""Orange County Water District: monthly pesticide use records, January 2020 to July 2026.

The release holds 93 files: 65 monthly "Pesticide Use Record" sheets in year folders 2020-2026
(photos of handwritten forms, plus scanned PDFs), and 28 files at the top level that are copies
of the same sheets: email-portfolio PDFs and one .msg whose attachments are the year-folder
sheets (rotated and mirrored, or byte-identical), plus one basin maintenance log.

The sheets are handwritten, and plain OCR does not read them reliably, so every sheet was read
by eye from an upscaled, contrast-stretched image. The readings are kept in
ocwd/ocwd-sheet-transcription.txt, one line per product amount, and this script turns them into
the normalized CSV. When the raw release folder is given, the script also hashes every file and
checks the duplicate relationships recorded in the inventory.

Outputs (data/incoming/2026-12/ocwd/):
  ocwd-pesticide-use-2020-2026.csv   one row per product amount on a monthly sheet
  ocwd-monthly-sheets.csv           one row per monthly sheet: month, rows, blank or not
  ocwd-file-inventory.csv           one row per released file: role and duplicate relationship
  normalize_summary.json            counts, date range, duplicates, hashes (when raw folder given)

Amounts are product ounces as written in the TOTAL OZ column, not pounds of active ingredient.
No pounds are derived. Nothing is loaded.

Privacy: the email wrappers carry sender and recipient names, email addresses and phone numbers.
None of that is read into the outputs; top-level files are listed by file name only. The sheets
themselves carry no personal names.

Usage (from the repo root):
    python data/incoming/2026-12/normalize_ocwd.py [<raw release folder>]
"""
import os, sys, csv, json, re, hashlib, collections

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'ocwd')
TX = os.path.join(OUT, 'ocwd-sheet-transcription.txt')

# Top-level files and the year-folder sheet each one repeats.
DUPLICATES = {
    'April 2026 Chem report.pdf': ('2026/April 2026.jpg', 'email PDF; attachment is the sheet, rotated 180 and mirrored'),
    'Aug 2024 chem report..pdf': ('2024/scan20240903_0001.pdf', 'email PDF; nested attachment is byte-identical to the sheet'),
    'August chem report .pdf': ('2023/August 2023.jpg', 'email PDF; attachment is the sheet, rotated 180 and mirrored'),
    'Chemical Report May 2026.pdf': ('2026/May 2026.jpg', 'email PDF; attachment is the sheet, rotated 180 and mirrored'),
    'December 2023 Chem report. .pdf': ('2023/December 2023.jpg', 'email PDF; attachment is the sheet, rotated 180 and mirrored'),
    'December 2024 Chem report.pdf': ('2024/December 2024.jpg', 'email PDF; attachment is the sheet, rotated 180 and mirrored'),
    'Feb Chem report .pdf': ('2024/February 2024.jpg', 'email PDF; attachment is the sheet, rotated 180 and mirrored'),
    'February 2023 chem report .pdf': ('2023/February 2023.jpg', 'email PDF; attachment is the sheet, rotated 180 and mirrored'),
    'Fwd_ May Chem report .pdf': ('2024/May 2024.jpg', 'email PDF; attachment is the sheet, rotated 180 and mirrored'),
    'Image_20251201_0004.pdf': ('2025/Image_20251201_0004.pdf', 'byte-identical copy'),
    'Image_20260408_0002.pdf': ('2026/Image_20260408_0002.pdf', 'same page image, file bytes differ (container metadata)'),
    'January 2025 Chemical Report.pdf': ('2025/January 2025.jpg', 'email PDF; attachment is the sheet, rotated 180 and mirrored'),
    'July 2026 Herbicide report .pdf': ('2026/July 2026.jpg', 'email PDF; attachment is the sheet, rotated 180 and mirrored'),
    'June 2026 Chemical Report .pdf': ('2026/June 2026.jpg', 'email PDF; attachment is the sheet, rotated 180 and mirrored'),
    'March 2024 OCWD Chem report .pdf': ('2024/March 2024.jpg', 'email PDF; attachment is the sheet, rotated 180 and mirrored'),
    'November 2024 chemical report.msg': ('2024/November 2024.jpg', 'Outlook message; attachment image is the sheet'),
    'November 2024 chemical report.pdf': ('2024/November 2024.jpg', 'email PDF; attachment image is the sheet'),
    'November Chem report .pdf': ('2023/November 2023.jpg', 'email PDF; attachment is the sheet, rotated 180 and mirrored'),
    'OCWC July Chem.pdf': ('2025/OCWC July Chem.pdf', 'byte-identical copy'),
    'OCWD Chem report December 2025.pdf': ('2025/December 2025.jpg', 'email PDF; attachment is the sheet, rotated 180 and mirrored'),
    'OCWD February chem report. .pdf': ('2026/February 2026.jpg', 'email PDF; attachment is the sheet, rotated 180 and mirrored'),
    'OCWD October Chem report. .pdf': ('2023/October 2023.jpg', 'email PDF; attachment is the sheet, rotated 180 and mirrored'),
    'OCWD chem report Jan 2023.pdf': ('2023/January 2023.jpg', 'email PDF; attachment is the sheet, rotated 180 and mirrored'),
    'October 2025 Chem report .pdf': ('2025/October 2025.jpg', 'email PDF; attachment is the sheet, rotated 180 and mirrored'),
    'October Chem report.pdf': ('2024/October 2024.jpg', 'email PDF; attachment is the sheet, rotated 180 and mirrored'),
    'September 2024 Chem.pdf': ('2024/September 2024.jpg', 'email PDF; attachment is the sheet, rotated 180 and mirrored'),
    'September 2025 chem report .pdf': ('2025/September 2025.jpg', 'email PDF; attachment is the sheet, rotated 180 and mirrored'),
}
MAINT_LOG = 'OCWD  Basin Maintenance 1542 July 2024.pdf'

PRODUCTS = {
    'round up custom': ('Roundup Custom', 'glyphosate'),
    'roundup custom': ('Roundup Custom', 'glyphosate'),
    'ranger pro': ('Ranger Pro', 'glyphosate'),
    'triclopyr 4': ('Triclopyr 4', 'triclopyr'),
}


def read_tx():
    rows = []
    for line in open(TX, encoding='utf-8'):
        if line.startswith('#') or not line.strip():
            continue
        p = [x.strip() for x in line.rstrip('\n').split('|')]
        p += [''] * (12 - len(p))
        rows.append(dict(zip(['source', 'report_month', 'row', 'area', 'date', 'chemical', 'epa',
                              'oz', 'mix', 'sf', 'county', 'note'], p[:12])))
    return rows


def parse_oz(raw):
    m = re.match(r'^([\d.]+)\s*(oz)?$', raw)
    if not m:
        return '', ''
    return m.group(1), ('oz' if m.group(2) else 'unit not written; column is TOTAL OZ')


def parse_area(raw):
    t = raw.strip()
    low = t.lower()
    if not t:
        return '', '', ''
    m = re.match(r'^(\d+)\s*/\s*(\d+)\s*ac', low)
    if m:
        return str(float(m.group(1)) / float(m.group(2))), 'acre', ''
    m = re.match(r'^(spot\s+)?([\d.]+)\s*ac', low)
    if m:
        kind = 'spot treatment over stated area' if m.group(1) else ''
        m = re.match(r'^([\d.]+)$', m.group(2))
        return m.group(1), 'acre', kind
    m = re.match(r'^(\d+)\s*sf$', low)
    if m:
        return m.group(1), 'sq ft', ''
    if low == 'point':
        return '', '', 'point treatment'
    if low == 'spot':
        return '', '', 'spot treatment'
    if low == 'stump':
        return '', '', 'stump treatment'
    m = re.match(r"^(\d+)'$", t)
    if m:
        return m.group(1), 'ft (as written)', 'linear measure as written'
    return '', '', 'unparsed: ' + t


def iso_date(d, month):
    y, m = month.split('-')
    p = d.split('/')
    if len(p) < 2:
        return '', ''
    dm, dd = int(p[0]), int(p[1])
    flag = '' if dm == int(m) else 'date month differs from report month'
    if len(p) == 3:
        yy = p[2]
        yy = '20' + yy if len(yy) == 2 else yy
        if yy != y:
            flag = (flag + '; ' if flag else '') + 'date year differs from report year'
    return f'{y}-{dm:02d}-{dd:02d}', flag


def main(raw=None):
    tx = read_tx()
    sheets = collections.OrderedDict()
    out = []
    for r in tx:
        sh = sheets.setdefault(r['source'], {'report_month': r['report_month'], 'rows': 0, 'blank': False, 'note': ''})
        if r['row'] == '0':
            sh['blank'] = True
            sh['note'] = r['note']
            continue
        sh['rows'] += 1
        prod, ai = PRODUCTS.get(r['chemical'].lower(), (r['chemical'], ''))
        oz, oznote = parse_oz(r['oz'])
        aval, aunit, akind = parse_area(r['sf'])
        date_iso, dflag = iso_date(r['date'], r['report_month'])
        flags = [x for x in [dflag] if x]
        note = r['note']
        if 'second amount' in note:
            flags.append('second amount on the same sheet row')
        if 'county written Orange' in note:
            flags.append('county written Orange for a Prado site')
        if 'header year written 2023' in note and r['row'] != '0':
            flags.append('sheet header year written 2023')
        # Single visual reading of handwriting; no independent second read.
        conf = 'medium'
        if 'county written Orange' in note or 'header year' in note:
            conf = 'medium'
        out.append({
            'record_id': f"ocwd-{len(out) + 1:03d}",
            'source_sheet': r['source'],
            'report_month': r['report_month'],
            'sheet_row': r['row'].rstrip('b'),
            'amount_index': 2 if r['row'].endswith('b') else 1,
            'application_date': date_iso,
            'date_as_written': r['date'],
            'area_as_written': r['area'],
            'product_as_written': r['chemical'],
            'product': prod,
            'active_ingredient': ai,
            'epa_reg_no': r['epa'],
            'amount_oz_as_written': r['oz'],
            'amount_oz': oz,
            'amount_note': oznote,
            'mix_pct_as_written': r['mix'],
            'treated_as_written': r['sf'],
            'treated_value': aval,
            'treated_unit': aunit,
            'treatment_type': akind,
            'county_as_written': r['county'],
            'confidence': conf,
            'flags': '; '.join(flags),
            'note': note,
        })

    os.makedirs(OUT, exist_ok=True)
    cols = list(out[0].keys())
    with open(os.path.join(OUT, 'ocwd-pesticide-use-2020-2026.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(out)

    with open(os.path.join(OUT, 'ocwd-monthly-sheets.csv'), 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['source_sheet', 'report_month', 'product_amount_rows', 'blank_sheet', 'note'])
        for k, v in sorted(sheets.items(), key=lambda kv: (kv[1]['report_month'], kv[0])):
            w.writerow([k, v['report_month'], v['rows'], 'yes' if v['blank'] else 'no', v['note']])

    inv = []
    hashes = {}
    if raw:
        for root, _, files in os.walk(raw):
            for fn in files:
                if fn.endswith(('.whl', '.gz')):
                    continue
                p = os.path.join(root, fn)
                rel = os.path.relpath(p, raw)
                hashes[rel] = hashlib.sha256(open(p, 'rb').read()).hexdigest()
    names = sorted(set(list(sheets) + list(DUPLICATES) + [MAINT_LOG]) | set(hashes))
    for n in names:
        if n in sheets:
            role, dup, how = 'monthly pesticide use record', '', ''
        elif n in DUPLICATES:
            role, (dup, how) = 'top-level copy', DUPLICATES[n]
        elif n == MAINT_LOG:
            role, dup, how = 'basin maintenance log and email text, not a pesticide use record', '2024/July 2024.jpg (second attachment only)', 'one attachment is the July 2024 sheet; the other is a maintenance table'
        else:
            role, dup, how = 'unknown', '', ''
        inv.append([n, role, dup, how, hashes.get(n, '')])
    with open(os.path.join(OUT, 'ocwd-file-inventory.csv'), 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['file', 'role', 'duplicate_of', 'relationship', 'sha256'])
        w.writerows(inv)

    checks = {}
    if raw:
        by = collections.defaultdict(list)
        for k, v in hashes.items():
            by[v].append(k)
        checks['byte_identical_groups'] = sorted(sorted(v) for v in by.values() if len(v) > 1)
        missing = [n for n in names if n not in hashes]
        checks['listed_files_missing_from_raw'] = missing
        for top, (sheet, how) in DUPLICATES.items():
            if how == 'byte-identical copy' and top in hashes and sheet in hashes:
                assert hashes[top] == hashes[sheet], top

    dates = sorted(r['application_date'] for r in out if r['application_date'])
    months = sorted(v['report_month'] for v in sheets.values())
    summary = {
        'released_files': len(inv),
        'monthly_sheets': len(sheets),
        'blank_sheets': sum(1 for v in sheets.values() if v['blank']),
        'sheets_with_rows': sum(1 for v in sheets.values() if v['rows']),
        'product_amount_rows': len(out),
        'sheet_rows': len({(r['source_sheet'], r['sheet_row']) for r in out}),
        'second_amount_rows': sum(1 for r in out if r['amount_index'] == 2),
        'top_level_copies': len(DUPLICATES),
        'maintenance_log_files': 1,
        'report_months_present': months,
        'months_without_sheet': [f'{y}-{m:02d}' for y in range(2020, 2027) for m in range(1, 13)
                                 if f'{y}-{m:02d}' <= months[-1] and f'{y}-{m:02d}' not in months],
        'application_date_min': dates[0],
        'application_date_max': dates[-1],
        'by_product': dict(collections.Counter(r['product'] for r in out)),
        'total_oz_by_product': {k: round(sum(float(r['amount_oz']) for r in out if r['product'] == k and r['amount_oz']), 2)
                                for k in sorted({r['product'] for r in out})},
        'by_county_as_written': dict(collections.Counter(r['county_as_written'] for r in out)),
        'by_year': dict(sorted(collections.Counter(r['report_month'][:4] for r in out).items())),
        'confidence': dict(collections.Counter(r['confidence'] for r in out)),
        'raw_checks': checks,
        'loaded': False,
    }
    with open(os.path.join(OUT, 'normalize_summary.json'), 'w') as f:
        json.dump(summary, f, indent=2)
        f.write('\n')
    print(json.dumps({k: v for k, v in summary.items() if k != 'report_months_present'}, indent=2))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else None)
