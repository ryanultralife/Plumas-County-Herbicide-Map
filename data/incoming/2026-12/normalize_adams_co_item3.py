#!/usr/bin/env python3
"""Adams County, Colorado CORA response, Item 3: agreements and purchase orders (2020-2026).

The release is 18 PDFs. Every file is an Adams County purchase order issued to one of three
herbicide suppliers (Frontier Fertilizer & Chemical, Van Diest Supply Co, Wilbur-Ellis Company
LLC). Most carry attachments: MAPO cooperative bid documents, bidder signature pages, MAPO
bid tally spreadsheets of vendor prices, and, for nine purchase orders from 2023 to 2026,
a vendor booking, sales order, projected-usage list or price quote.

None of the documents is an application record. There are no application dates, treatment
locations, acres or application rates. The product lines are purchases, orders or quotes,
so nothing here is mapped and nothing is staged.

The quote pages for 2023 and 2024 are scans, so every header and product line was
transcribed into adams-co/adams-co-item3-transcription.txt. This script turns that
transcription into CSVs and checks the arithmetic: line totals against the printed
document total where one is printed, and against the purchase order total.

Outputs (data/incoming/2026-12/adams-co/):
  adams-co-item3-purchase-orders.csv   one row per purchase order
  adams-co-item3-purchase-lines.csv    one row per product line on an attached order or quote
  adams-co-item3-file-inventory.csv    one row per released PDF (written when the raw folder is given)
  normalize_summary.json               counts and checks

Usage (from the repo root):
    python3 data/incoming/2026-12/normalize_adams_co_item3.py [<raw release folder>]
"""
import csv, hashlib, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'adams-co')
TX = os.path.join(OUT, 'adams-co-item3-transcription.txt')

ZIP_SHA256 = '4bb79e967807f4003464793340b1b04c6926b8a6ba6e5aba0da7699cfacab21b'

# Released file name -> purchase order number. File names carry no personal data.
FILES = {
    'PO 17640_PESTICIDES_FRONTIER FERTILIZER & CHEMICAL.PDF': '17640',
    'PO 17641_ PESTICIDES_ VAN DIEST SUPPLY CO.PDF': '17641',
    'PO 17642_ PESTICIDES FOR WEED PROG_ WILBUR-ELLIS COMPANY LLC.PDF': '17642',
    'PO 18479 - PESTICIDES FOR WEED PROGRAM - WILBUR-ELLIS COMPANY LLC.PDF': '18479',
    'PO 18480 - WEED PROGRAM PESTICIDES - VAN DIEST SUPPLY CO.PDF': '18480',
    'PO 18481 - PESTICIDES - FRONTIER FERTILIZER & CHEMICAL.PDF': '18481',
    'PO 19543 - WEED PROGRAM PESTICIDES - WILBUR-ELLIS COMPANY LLC.PDF': '19543',
    'PO 19544 - WEED PROGRAM PESTICIDES - VAN DIEST SUPPLY CO.PDF': '19544',
    'PO 19566 - WEED PROGRAM PESTICIDES - FRONTIER FERTILIZER & CHEMICAL.PDF': '19566',
    'PO 20925 - HERBICIDES - FRONTIER FERTILIZER & CHEMICAL.PDF': '20925',
    'PO 20926 - HERBICIDES - WILBUR-ELLIS COMPANY LLC.PDF': '20926',
    'PO 21759 - HERBICIDES - FRONTIER FERTILIZER & CHEMICAL.PDF': '21759',
    'PO 21760 - HERBICIDES - WILBUR-ELLIS COMPANY LLC.PDF': '21760',
    'PO 23099 HERBICIDES WILBUR-ELLIS COMPANY LLC.PDF': '23099',
    'PO 23209 CHEMICALS FRONTIER FERTILIZER & CHEMICAL.PDF': '23209',
    'PO 23306 SPRAY CHEMICALS 2025 VAN DIEST SUPPLY CO.PDF': '23306',
    'PO#24118 Herbicides MAPO Pricing- Van Diest Supply Company.PDF': '24118',
    'PO#24119 Herbicides MAPO Pricing- Wilbur-Ellis Company.PDF': '24119',
}


def num(s):
    return float(s) if s not in ('', None) else None


def read_transcription():
    pos, lines = [], []
    with open(TX, encoding='utf-8') as fh:
        for raw in fh:
            raw = raw.rstrip('\n')
            if not raw or raw.startswith('#'):
                continue
            p = raw.split('|')
            if p[0] == 'PO':
                pos.append(dict(po_number=p[1], order_date=p[2], vendor=p[3], po_description=p[4],
                                po_total_usd=p[5], mapo_reference=p[6], pages=int(p[7]), attachments=p[8]))
            elif p[0] == 'Q':
                lines.append(dict(po_number=p[1], document_kind=p[2], product_as_written=p[3],
                                  quantity=p[4], quantity_unit=p[5], package_as_written=p[6],
                                  price=p[7], price_basis=p[8], line_total_usd=p[9]))
    return pos, lines


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def main():
    raw_dir = sys.argv[1] if len(sys.argv) > 1 else None
    pos, lines = read_transcription()
    by_po = {p['po_number']: p for p in pos}
    assert len(pos) == 18, len(pos)

    # Product lines per PO, and arithmetic checks.
    summary = {'zip_sha256': ZIP_SHA256, 'purchase_orders': len(pos), 'product_lines': len(lines), 'checks': {}}
    for p in pos:
        pl = [l for l in lines if l['po_number'] == p['po_number']]
        p['product_lines'] = len(pl)
        p['record_type'] = 'purchase order (procurement), not an application record'
        printed = [num(l['line_total_usd']) for l in pl if l['line_total_usd']]
        if pl and len(printed) == len(pl):
            s = round(sum(printed), 2)
            p['product_lines_total_usd'] = f'{s:.2f}'
            p['product_lines_total_matches_po'] = 'yes' if abs(s - float(p['po_total_usd'])) < 0.005 else 'no'
        elif pl:
            ext = 0.0
            ok = True
            for l in pl:
                if l['price'] and l['quantity']:
                    # 'per 2 containers' prices already cover the whole quantity.
                    mult = 1.0 if l['price_basis'].startswith('per 2 ') else float(l['quantity'])
                    ext += float(l['price']) * mult
                else:
                    ok = False
            p['product_lines_total_usd'] = f'{ext:.2f} (cases needed x cost per case, computed)' if ok else ''
            p['product_lines_total_matches_po'] = ('yes' if abs(ext - float(p['po_total_usd'])) < 0.005 else 'no') if ok else ''
        else:
            p['product_lines_total_usd'] = ''
            p['product_lines_total_matches_po'] = ''
        # Where a unit price and a printed line total exist, check quantity x unit price.
        for l in pl:
            l['vendor'] = p['vendor']
            l['order_date'] = p['order_date']
            l['record_type'] = 'purchase / order / quote line, not an application'
            if l['price'] and l['line_total_usd'] and l['price_basis'].split()[-1] in (l['quantity_unit'], 'case', 'btl', 'jug', 'quart'):
                calc = float(l['price']) * float(l['quantity'])
                l['qty_x_price_matches_line_total'] = 'yes' if abs(calc - float(l['line_total_usd'])) < 0.01 else 'no'
            else:
                l['qty_x_price_matches_line_total'] = ''

    po_cols = ['po_number', 'order_date', 'vendor', 'po_description', 'po_total_usd', 'mapo_reference', 'pages',
               'attachments', 'product_lines', 'product_lines_total_usd', 'product_lines_total_matches_po', 'record_type']
    with open(os.path.join(OUT, 'adams-co-item3-purchase-orders.csv'), 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, fieldnames=po_cols, lineterminator='\n')
        w.writeheader()
        for p in pos:
            w.writerow({k: p[k] for k in po_cols})

    ln_cols = ['po_number', 'order_date', 'vendor', 'document_kind', 'product_as_written', 'quantity', 'quantity_unit',
               'package_as_written', 'price', 'price_basis', 'line_total_usd', 'qty_x_price_matches_line_total', 'record_type']
    with open(os.path.join(OUT, 'adams-co-item3-purchase-lines.csv'), 'w', newline='', encoding='utf-8') as fh:
        w = csv.DictWriter(fh, fieldnames=ln_cols, lineterminator='\n')
        w.writeheader()
        for l in lines:
            w.writerow({k: l[k] for k in ln_cols})

    summary['po_total_usd_sum'] = round(sum(float(p['po_total_usd']) for p in pos), 2)
    summary['pos_with_product_lines'] = sorted({l['po_number'] for l in lines})
    summary['line_checks'] = {
        'qty_x_price_yes': sum(1 for l in lines if l['qty_x_price_matches_line_total'] == 'yes'),
        'qty_x_price_no': sum(1 for l in lines if l['qty_x_price_matches_line_total'] == 'no'),
    }
    summary['po_checks'] = {p['po_number']: [p['product_lines_total_usd'], p['product_lines_total_matches_po']]
                            for p in pos if p['product_lines']}

    if raw_dir:
        folder = raw_dir
        sub = [d for d in os.listdir(raw_dir) if os.path.isdir(os.path.join(raw_dir, d))]
        if sub and not any(f.upper().endswith('.PDF') for f in os.listdir(raw_dir)):
            folder = os.path.join(raw_dir, sub[0])
        found = sorted(f for f in os.listdir(folder) if f.upper().endswith('.PDF'))
        rows = []
        for f in found:
            path = os.path.join(folder, f)
            pages = ''
            try:
                info = subprocess.run(['pdfinfo', path], capture_output=True, text=True).stdout
                pages = next((x.split()[1] for x in info.splitlines() if x.startswith('Pages:')), '')
            except FileNotFoundError:
                pass
            po = FILES.get(f, '')
            rows.append({'file_name': f, 'sha256': sha256(path), 'bytes': os.path.getsize(path), 'pages': pages,
                         'po_number': po, 'vendor': by_po[po]['vendor'] if po else '',
                         'order_date': by_po[po]['order_date'] if po else ''})
        with open(os.path.join(OUT, 'adams-co-item3-file-inventory.csv'), 'w', newline='', encoding='utf-8') as fh:
            w = csv.DictWriter(fh, fieldnames=['file_name', 'sha256', 'bytes', 'pages', 'po_number', 'vendor', 'order_date'], lineterminator='\n')
            w.writeheader()
            w.writerows(rows)
        summary['raw_files_found'] = len(found)
        summary['raw_files_matched'] = sum(1 for r in rows if r['po_number'])
        summary['pages_match_transcription'] = all(
            str(by_po[r['po_number']]['pages']) == str(r['pages']) for r in rows if r['po_number'])

    with open(os.path.join(OUT, 'normalize_summary.json'), 'w', encoding='utf-8') as fh:
        json.dump(summary, fh, indent=2)
        fh.write('\n')
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
