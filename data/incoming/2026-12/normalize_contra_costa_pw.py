#!/usr/bin/env python3
"""Contra Costa County Public Works / Flood Control District, PRR-2026-356 (released 2026-12-22).

The release is 92 PDFs (519 pages) in four groups:
  * Bowman Files (Recommendations): 59 pest control recommendations (PCRs) written by the
    County's pest control adviser contractor for 2022-2026. These are planned work: mix or
    application rates for county rights of way, access roads, parcels and aquatic sites.
    They carry no application date, no treated amount and no site list.
  * Crew 91 Chemical Use and Inventory, 2025 and 2026: 18 scanned monthly packets (191 pages)
    of handwritten "Crew 91 Daily Chemical Use and Inventory Report Summary" sheets, with some
    monthly summary use report pages. The daily sheets have a date, a road or location and
    per-product amounts, but they are handwriting on scans.
  * Contracts and Task Orders: 15 files, consultant contracts and task orders. Not use records.

Nothing in the release is loaded. The recommendations are planned, not confirmed applications.
The daily crew sheets are the only records with a date, a product and a location together, and
they are handwritten scans that have not been transcribed; no OCR tool was used and none of
their values are read here. The state PUR rows already on the site for this operator
(CCC DEPT OF PUBLIC WORKS, permit 070112C, 2021-2025) are monthly county-level rows with no
coordinates, so the monthly totals in the release add nothing that can be mapped.

Outputs (data/incoming/2026-12/contra-costa-pw/):
  contra-costa-pw-file-inventory.csv          one row per released PDF: group, pages, text layer, SHA-256
  contra-costa-pw-recommendations-2022-2026.csv  one row per recommendation (planned work)
  contra-costa-pw-recommendation-products.csv    one row per product line on a recommendation
  normalize_summary.json                      counts and checks

Usage (from the repo root):
    python3 data/incoming/2026-12/normalize_contra_costa_pw.py <raw release folder>

The raw release folder is the unzipped archive (the folder that holds the four group folders,
or its parent). Raw files are held outside git and are not committed.
"""
import csv, hashlib, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'contra-costa-pw')
ZIP_SHA256 = 'd67c4862842f00cc5b533d1f123d7c0361d91a134390a9deea9663f9d4354582'

# Two task order file names carry staff initials; they are listed without them.
def public_name(f):
    if f.startswith('Task Order 6 - PCA 2022 Updates') and f.endswith('sign.pdf'):
        return 'Task Order 6 - PCA 2022 Updates signed.pdf'
    if f.startswith('Task Order 10 - ') and 'Task Order 10 2024-25 signed.pdf' in f:
        return 'Task Order 10 - Signed Task Order 10 2024-25 signed.pdf'
    return f


def find_root(p):
    for cand in (p, *[os.path.join(p, d) for d in sorted(os.listdir(p)) if os.path.isdir(os.path.join(p, d))]):
        if os.path.isdir(os.path.join(cand, 'Bowman Files (Recommendations)')):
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


def clean(s):
    s = s.replace('\u2010', '-').replace('\u2011', '-').replace('\u2013', '-').replace('\u2012', '-')
    s = s.replace('\u2022', ' ').replace('\uf0b7', ' ')
    return ' '.join(s.split())


def group_of(rel):
    top = rel.split('/')[0]
    if top.startswith('Bowman'):
        return 'recommendations'
    if top.startswith('Crew 91'):
        return 'crew91_chemical_use_inventory'
    if top.startswith('Contracts'):
        return 'contracts_task_orders'
    return 'other'


def site_type(loc, name):
    s = (loc + ' ' + name).lower()
    tags = []
    if 'aquatic' in s or 'in or near water' in s:
        tags.append('aquatic')
    if 'access road' in s:
        tags.append('access roads')
    if 'right' in s and 'way' in s or 'row' in s.split() or 'shoulder' in s or 'median' in s:
        tags.append('rights of way')
    if 'parcel' in s:
        tags.append('parcels')
    if 'basin' in s:
        tags.append('basins')
    if 'creek' in s or 'channel' in s or 'riparian' in s:
        tags.append('creeks/channels/riparian')
    if 'cut stump' in s:
        tags.append('cut stump')
    return '; '.join(dict.fromkeys(tags))


def parse_reco(p, rel):
    t = clean_lines(text(p))
    lines = t.splitlines()
    flat = '\n'.join(lines)
    exp = re.search(r'Expiration Date:\s*([\d/]+)', flat)
    sig = re.search(r'Adviser Signature.*?(\d{1,2}/\d{1,2}/\d{2,4})', flat, re.S)
    loc = re.search(r'\d\.\s*(?:Locations?|Creeks|Areas|Sites) to be Treated:\s*(.*?)(?=\n\s*\d\.\s|\s\d\.\s*(?:Commodity|Areas|Acres))', flat, re.S)
    acres = re.search(r'Acres or Units to be Treated:\s*(.*?)(?=\s*\d\.\s*Methods?|\n)', flat)
    meth = re.search(r'\d\.\s*Methods? of Application:\s*(.*?)(?=\n\s*\d\.\s)', flat, re.S)
    start = next((i for i, l in enumerate(lines) if re.match(r'\s*8\s*\.\s', l)), None)
    prods = []
    if start is not None:
        for l in lines[start + 1:]:
            s = clean(l)
            if re.match(r'9\s*\.', s):
                break
            if s:
                if re.match(r'(Application|Mixing|Tank Mix and App)', s) and not s.startswith(('Application Rate', 'Tank Mix Rate')):
                    break
                prods.append(s)
    base = os.path.basename(rel)
    year = rel.split('/')[1] if '/' in rel else ''
    code = re.search(r'\b((?:AQ|AR|CS|PA|RS)-?\d+[A-Za-z]?\d?)\b', base)
    return {
        'file': base,
        'folder_year': year,
        'reco_code': code.group(1) if code else '',
        'expiration_date': iso(exp.group(1)) if exp else '',
        'adviser_signature_date': iso(sig.group(1)) if sig else '',
        'locations_to_be_treated': clean(loc.group(1)) if loc else '',
        'site_types': site_type(clean(loc.group(1)) if loc else '', base),
        'acres_or_units': clean(acres.group(1)) if acres else '',
        'method_of_application': clean(meth.group(1)) if meth else '',
        'product_lines_as_written': ' | '.join(prods),
        'revised': 'yes' if 'REVISED' in base.upper() else '',
    }, prods


def clean_lines(t):
    return '\n'.join(clean(l) for l in t.replace('\u2010', '-').splitlines())


def iso(d):
    m = re.match(r'(\d{1,2})/(\d{1,2})/(\d{2,4})$', d)
    if not m:
        return d
    y = int(m.group(3))
    y = y + 2000 if y < 100 else y
    return f'{y:04d}-{int(m.group(1)):02d}-{int(m.group(2)):02d}'


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    root = find_root(sys.argv[1])
    os.makedirs(OUT, exist_ok=True)
    inv, recos, prodrows = [], [], []
    for r, _, fs in os.walk(root):
        for f in fs:
            if not f.lower().endswith('.pdf'):
                continue
            p = os.path.join(r, f)
            rel = os.path.relpath(p, root)
            t = text(p)
            c = len(re.sub(r'\s', '', t))
            g = group_of(rel)
            shown = public_name(f)
            folder = os.path.dirname(rel)
            inv.append({
                'folder': folder,
                'file': shown,
                'group': g,
                'pages': pages(p),
                'text_layer': 'yes' if c >= 300 else 'no (scan)',
                'bytes': os.path.getsize(p),
                'sha256': sha256(p),
            })
            if g == 'recommendations':
                rec, prods = parse_reco(p, rel)
                recos.append(rec)
                letter = ''
                for s in prods:
                    m = re.match(r'^([A-H])\s*\.', s)
                    if m:
                        letter = m.group(1)
                        kind = 'product'
                    elif re.match(r'(Mix Rate|Tank Mix Rate|Application Rate|Broadcast Application Rate)', s):
                        kind = 'rate'
                    elif re.match(r'(Application|Mixing|Tank Mix and App)', s):
                        kind = 'instructions'
                    else:
                        kind = 'continuation'
                    prodrows.append({'file': rec['file'], 'folder_year': rec['folder_year'],
                                     'reco_code': rec['reco_code'], 'item': letter, 'kind': kind,
                                     'text_as_written': s})
    inv.sort(key=lambda x: (x['folder'], x['file']))
    recos.sort(key=lambda x: (x['folder_year'], x['file']))
    write(os.path.join(OUT, 'contra-costa-pw-file-inventory.csv'), inv)
    write(os.path.join(OUT, 'contra-costa-pw-recommendations-2022-2026.csv'), recos)
    write(os.path.join(OUT, 'contra-costa-pw-recommendation-products.csv'), prodrows)
    groups = {}
    for x in inv:
        g = groups.setdefault(x['group'], {'files': 0, 'pages': 0, 'scans': 0})
        g['files'] += 1
        g['pages'] += int(x['pages'] or 0)
        g['scans'] += x['text_layer'] != 'yes'
    summary = {
        'request': 'Contra Costa County Public Works PRR-2026-356',
        'request_row': 'cc-pw-flood-roadside',
        'received': '2026-12-22',
        'archive_sha256': ZIP_SHA256,
        'files': len(inv),
        'pages': sum(int(x['pages'] or 0) for x in inv),
        'groups': groups,
        'recommendations': len(recos),
        'recommendations_by_folder_year': count(r['folder_year'] for r in recos),
        'recommendations_missing_location': sum(1 for r in recos if not r['locations_to_be_treated']),
        'recommendations_missing_expiration': sum(1 for r in recos if not r['expiration_date']),
        'recommendation_product_lines': len(prodrows),
        'loaded_rows': 0,
        'status': 'received, not loaded',
    }
    with open(os.path.join(OUT, 'normalize_summary.json'), 'w') as fh:
        json.dump(summary, fh, indent=2)
        fh.write('\n')
    print(json.dumps(summary, indent=2))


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


if __name__ == '__main__':
    main()
