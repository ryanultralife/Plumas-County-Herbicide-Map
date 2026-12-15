#!/usr/bin/env python3
"""Mariposa County: one 'MSPUR Non-Ag, Non-Prod Ag Monthly Report' (2 pages, 16 product lines, 1/2026).

The report is filed by a pest-control business, not a permit holder (permit shown as N/A), and does not
say which customer the work was for. Source is a text PDF read with pdftotext -layout (poppler).
Dropped before anything is written: the business address and phone and the license number.
Operator (business) name is kept, as for the other monthly summaries. Nothing is geocoded.

Usage (from the repo root):
    python data/incoming/2026-12/normalize_mariposa_pw.py <raw folder>
"""
import os, sys, re, csv, json, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'mariposa-pw')
SRC = 'PRA 26-1697 Ag Pur.pdf'
LINE = re.compile(r'^(\d{1,2})\s+(\S+)\s+(.+?)\s{2,}(\d+)\s+([\d.]+)\s+(QT|OZ|PT|GA|LB|GR)\s+(\d+)\s+(.+?)\s*$')
EMAIL = re.compile(r'[\w.+-]+@[\w-]+\.[\w.]+')
PHONE = re.compile(r'\(?\d{3}\)?[-. ]\d{3}[-. ]\d{4}')


def main(raw):
    os.makedirs(OUT, exist_ok=True)
    txt = subprocess.run(['pdftotext', '-layout', os.path.join(raw, SRC), '-'], capture_output=True, text=True, check=True).stdout
    lines = txt.splitlines()
    doc = next((lines[i + 1].strip() for i, l in enumerate(lines) if l.strip() == 'Document #'), '')
    mo = re.search(r'\s(\d{1,2})/(\d{4})\s+(\d+)\s*$', next(l for l in lines if re.search(r'\d+/\d{4}\s+\d+\s*$', l)))
    month, year, total = int(mo.group(1)), int(mo.group(2)), int(mo.group(3))
    opname = ''
    for i, l in enumerate(lines):
        if l.strip().startswith('Operator Name'):
            opname = ' '.join(lines[i + 1].split('  ')[0].split()).upper(); break
    rows = []
    for i, l in enumerate(lines):
        m = LINE.match(l.strip().replace('\f', ''))
        if not m:
            continue
        prod = m.group(3).strip()
        nxt = lines[i + 1] if i + 1 < len(lines) else ''
        if nxt.strip() and not re.match(r'^\s*\d', nxt) and nxt.startswith(' ' * 20) and 'Operator' not in nxt \
                and 'MSPUR' not in nxt and not re.search(r'\d{2,}', nxt) and '40 RIGHTS' not in nxt:
            prod += ' ' + nxt.strip()
        rows.append(dict(line=int(m.group(1)), month_year=f'{year}-{month:02d}-01', operator_name=opname,
                         product=prod, epa_reg_no=m.group(2), quantity_used=m.group(5), quantity_units=m.group(6),
                         n_appl=int(m.group(4)), commodity_code=m.group(7), commodity=m.group(8), document_no=doc))
    assert sum(r['n_appl'] for r in rows) == total, (sum(r['n_appl'] for r in rows), total)
    for r in rows:
        assert not any(rx.search(str(v)) for v in r.values() for rx in (EMAIL, PHONE))
    with open(os.path.join(OUT, 'mariposa-monthly-summary-2026-01.csv'), 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator='\n'); w.writeheader(); w.writerows(rows)
    s = dict(source='2-page monthly report, text layer', lines=len(rows), total_applications_reported=total,
             total_applications_summed=sum(r['n_appl'] for r in rows), month=f'{year}-{month:02d}',
             dropped=['operator address', 'operator phone', 'license number'])
    json.dump(s, open(os.path.join(OUT, 'normalize_summary.json'), 'w'), indent=1)
    print(json.dumps(s, indent=1))


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(f"usage: python {os.path.basename(sys.argv[0])} <raw folder>")
    main(sys.argv[1])
