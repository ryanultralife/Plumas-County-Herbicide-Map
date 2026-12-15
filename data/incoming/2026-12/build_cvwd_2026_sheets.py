#!/usr/bin/env python3
"""CVWD 2026 monthly herbicide spray sheets (pilot, 192 pages): build the transcription CSV from the page reads.

Source: the 2026 month-named scans (files 097-107 and 109, one sheet per page). Each page was read from its
image with vision assistance (not OCR) into a JSON line (cvwd-2026-sheets-reads-firstpass.jsonl); a sample of pages was
re-read independently and compared (cvwd-2026-sheets-check.csv); the 15 sampled pages that disagreed were settled by a
third read (cvwd-2026-sheets-adjudication.csv) and the final reads are cvwd-2026-sheets-reads.jsonl. This script turns the reads into one row per
product line and adds the derived glyphosate pounds.

Rows: for each application, an AquaMaster row (tank mix amount from the chart row circled or the number written),
a surfactant row (the chart's third column; the product name is not written on the sheet) and one row per extra
handwritten product line in the margin (R-11, Rodeo, ...). Blank means illegible, not marked, or not written.

Derived (flagged): glyphosate lb a.i. = AquaMaster gallons x 5.4 (the label states 5.4 lb of glyphosate, isopropylamine
salt, per gallon of product; 4.0 lb acid equivalent). It is a calculation from the mix volume, not a reported figure.

Not transcribed on purpose: applicator signatures and names, truck numbers, work-order numbers.

Usage (from the repo root):
    python data/incoming/2026-12/build_cvwd_2026_sheets.py
"""
import os, json, csv, re

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, 'cvwd')
LB_PER_GAL = 5.4
FILES = {
    '097': '097 1-2026.pdf', '098': '098 10-2026.pdf', '099': '099 11-2026.pdf', '100': '100 12-1-26.pdf',
    '101': '101 2-2026.pdf', '102': '102 3-2026.pdf', '103': '103 4-2026.pdf', '104': '104 6-2026.pdf',
    '105': '105 5-2026.pdf', '106': '106 7-2026.pdf', '107': '107 9-2026.pdf', '109': '109 8-2026.pdf',
}
COLS = ['source_file', 'source_page', 'sheet_date_as_written', 'sheet_date_iso', 'location_text', 'length_ft',
        'length_ft_as_written', 'product', 'amount', 'unit', 'tank_water_gal', 'amount_basis',
        'derived_glyphosate_lb_ai', 'derived_flag', 'confidence', 'independent_check', 'illegible_fields', 'flags', 'reader_notes']


def num(x):
    if x is None or x == '':
        return ''
    return ('%g' % x) if isinstance(x, (int, float)) else str(x)


def main():
    reads = [json.loads(l) for l in open(os.path.join(D, 'cvwd-2026-sheets-reads.jsonl')) if l.strip()]
    check = {}
    cp = os.path.join(D, 'cvwd-2026-sheets-check.csv')
    if os.path.exists(cp):
        for r in csv.DictReader(open(cp)):
            check[r['page_id']] = r['page_result']
    adj = set()
    ap = os.path.join(D, 'cvwd-2026-sheets-adjudication.csv')
    if os.path.exists(ap):
        adj = {r['page_id'] for r in csv.DictReader(open(ap))}
    rows = []
    for pg in reads:
        doc, page = pg['page_id'].split('-')
        flags_pg = list(pg.get('page_flags') or [])
        for i, a in enumerate(pg['applications']):
            mix = a.get('mix') or {}
            ill = ';'.join(a.get('illegible_fields') or [])
            flags = list(flags_pg)
            iso = a.get('date_iso') or ''
            if iso and not iso.startswith('2026'):
                flags.append('year_as_written_not_2026')
            if pg['page_id'] in adj:
                flags.append('disagreement_resolved_by_third_read')
            if len(pg['applications']) > 1:
                flags.append('multiple_applications_on_page')
            base = {
                'source_file': FILES[doc], 'source_page': int(page),
                'sheet_date_as_written': a.get('date_as_written', ''), 'sheet_date_iso': iso,
                'location_text': a.get('location_text', ''), 'length_ft': num(a.get('length_ft')),
                'length_ft_as_written': a.get('length_ft_as_written', ''),
                'tank_water_gal': num(mix.get('tank_water_gal')),
                'amount_basis': mix.get('basis', ''),
                'confidence': a.get('confidence', ''),
                'independent_check': check.get(pg['page_id'], 'not_sampled'),
                'illegible_fields': ill,
                'reader_notes': a.get('notes', ''),
            }
            def add(product, amount, unit, derived=False, f=None):
                r = dict(base)
                r.update({'product': product, 'amount': num(amount), 'unit': unit, 'flags': ';'.join(flags + (f or []))})
                lb = ''
                if derived and amount not in (None, '') and unit == 'gal':
                    lb = '%.1f' % (float(amount) * LB_PER_GAL)
                r['derived_glyphosate_lb_ai'] = lb
                r['derived_flag'] = 'derived: gal x 5.4 lb a.i. per gal (label)' if lb else ''
                rows.append(r)
            add('AquaMaster (glyphosate)', mix.get('aquamaster_gal'), 'gal' if mix.get('aquamaster_gal') is not None else '', derived=True)
            if mix.get('surfactant_amount') is not None:
                u = mix.get('surfactant_unit_as_written') or ('gal' if mix.get('basis') == 'circled_chart_row' else '')
                add('surfactant (chart column; product not named on sheet)', mix.get('surfactant_amount'), u)
            for m in a.get('margin_products') or []:
                add(m.get('product', ''), m.get('amount_as_written', ''), m.get('unit_as_written', ''), f=['margin_note_unit_not_written'] if not m.get('unit_as_written') else None)
    with open(os.path.join(D, 'cvwd-2026-sheets-transcription.csv'), 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=COLS)
        w.writeheader(); w.writerows(rows)
    print(len(reads), 'pages', len(rows), 'rows')


if __name__ == '__main__':
    main()
