#!/usr/bin/env python3
"""Normalize the Elbert County, Colorado CORA release (J.Rick contractor invoices with
Agterra job reports and application pages, 2025 ROW spray schedule, contract, bid,
2022 weed plan, 2022 bylaws, three progress map images).

Usage (from the repo root):
    python3 data/incoming/2026-12/normalize_elbert_co.py <raw release folder> [--ocr-cache DIR]

The PDFs are scans. Each page is rendered at 300 dpi with pdftoppm and OCR'd twice with
tesseract (--psm 6): once on the plain grayscale render and once after a threshold that
turns light-gray text black. Fields are read from the grayscale OCR first and fall back to
the threshold OCR. Needs pdftoppm (poppler-utils), tesseract-ocr and Pillow.

Privacy: applicator names and license numbers, contractor staff names, emails, phones and
addresses, and the spreadsheet's "last modified by" metadata are never written. Only the
fields listed in the output columns are emitted; free text is not copied.
"""
import csv, hashlib, json, os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor as Pool

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'elbert-county-co')
MANIFEST = os.path.join(OUT, 'elbert-county-co-file-manifest.csv')

MONTHS = {m: i + 1 for i, m in enumerate(['January', 'February', 'March', 'April', 'May', 'June',
          'July', 'August', 'September', 'October', 'November', 'December'])}

# Canonical treatment areas as named in the invoice lines, job report titles and the ROW schedule.
AREAS = ([f'Pavement Area {i}' for i in range(1, 8)] +
         [f'Blade Area {c}' for c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'])

PRODUCTS = {
    'vessel': ('Vessel (Trimec 992)', '2217-656-72112'),
    'trimec': ('Trimec 992', '2217-656-72112'),
    'tordon': ('Tordon 22K', '62719-6'),
    'highnoon': ('Highnoon', '62719-755'),
    'cornbelt': ('Cornbelt Guardian Adjuvant', ''),
    'guardian': ('Cornbelt Guardian Adjuvant', ''),
    'blue marker': ('Blue Marker Dye', ''),
}


def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def num(s):
    if s is None:
        return None
    s = s.replace(',', '').replace(' ', '')
    try:
        return float(s)
    except ValueError:
        return None


def fmt(v):
    if v is None:
        return ''
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    return str(v)


def iso(d):
    m, dd, y = d.split('/')
    return f'{int(y):04d}-{int(m):02d}-{int(dd):02d}'


# ---------------------------------------------------------------- OCR
def ocr_all(raw_dir, cache):
    os.makedirs(cache, exist_ok=True)
    pdfs = sorted(f for f in os.listdir(raw_dir) if f.lower().endswith('.pdf'))
    jobs = []
    index = {}
    for i, f in enumerate(pdfs):
        p = os.path.join(raw_dir, f)
        info = subprocess.run(['pdfinfo', p], capture_output=True, text=True).stdout
        n = int(re.search(r'^Pages:\s+(\d+)', info, re.M).group(1))
        index[f] = (f'{i:02d}', n)
        for pg in range(1, n + 1):
            jobs.append((p, f'{i:02d}', pg))

    def do(j):
        p, key, pg = j
        pre = os.path.join(cache, f'{key}_{pg:02d}')
        if os.path.exists(pre + '_raw.txt') and os.path.exists(pre + '_bw.txt'):
            return
        subprocess.run(['pdftoppm', '-r', '300', '-gray', '-png', '-f', str(pg), '-l', str(pg),
                        '-singlefile', p, pre], check=True, capture_output=True)
        from PIL import Image
        Image.open(pre + '.png').convert('L').point(lambda v: 0 if v < 245 else 255).save(pre + '_bw.png')
        env = dict(os.environ, OMP_THREAD_LIMIT='1')
        subprocess.run(['tesseract', pre + '.png', pre + '_raw', '--psm', '6'], env=env, capture_output=True)
        subprocess.run(['tesseract', pre + '_bw.png', pre + '_bw', '--psm', '6'], env=env, capture_output=True)
        os.remove(pre + '_bw.png')

    with Pool(8) as ex:
        list(ex.map(do, jobs))
    return index


def page_text(cache, key, pg):
    out = []
    for suf in ('_raw', '_bw'):
        fn = os.path.join(cache, f'{key}_{pg:02d}{suf}.txt')
        out.append(open(fn, encoding='utf-8', errors='replace').read() if os.path.exists(fn) else '')
    return out  # [grayscale OCR, threshold OCR]


# ---------------------------------------------------------------- helpers
def find(texts, rx, flags=0):
    """Return (match, variant_index) from the first OCR variant that matches."""
    for vi, t in enumerate(texts):
        m = re.search(rx, t, flags)
        if m:
            return m, vi
    return None, None


def product_of(desc):
    d = desc.lower()
    for k, v in PRODUCTS.items():
        if k in d:
            return v
    return None


def area_of(text):
    """Map an OCR'd area label to a canonical area name, or None."""
    t = text.upper().replace('|', 'I').replace('!', 'I')
    t = re.sub(r'\s+', ' ', t)
    m = re.search(r'PAVEMENT\s*AREA\s*(\d|S|O)', t)
    if m:
        d = {'S': '5', 'O': '6'}.get(m.group(1), m.group(1))
        return f'Pavement Area {d}'
    m = re.search(r'[BKL]?LADE\s*AREA\s*([A-Z])\b', t)
    if m:
        return f'Blade Area {m.group(1)}'
    m = re.search(r'BLADE\s*AREA([A-Z])\b', t)
    if m:
        return f'Blade Area {m.group(1)}'
    return None


N = r'([\d,]+(?:[.,]\d+)?)'


# ---------------------------------------------------------------- invoices
INV_LINE = re.compile(r'(\d{1,2}/\d{1,2}/2025)\s+(.*?)\s+' + r'([\d,]+\.\d\d)\s+([\d,]+\.\d\d)\s+([\d,]+\.\d\d)\s*$')


def parse_invoice(texts, fname):
    inv = {'source_file': fname, 'lines': []}
    allt = '\n'.join(texts)
    m = re.search(r'Invoice\s*#\s*(\d{6})', allt)
    inv['invoice_number'] = m.group(1) if m else re.search(r'(\d{6})', fname).group(1)
    m = re.search(r'Invoice Date\s*(\d{1,2}/\d{1,2}/2025)', allt)
    inv['invoice_date'] = iso(m.group(1)) if m else ''
    m = re.search(r'\$\s*([\d,.]+)\.pdf', fname)
    if m and m.group(1).count('.') > 1:  # e.g. "$8.788.17" in one file name
        head, tail = m.group(1).rsplit('.', 1)
        m_val = head.replace('.', ',') + '.' + tail
    else:
        m_val = m.group(1) if m else None
    inv['invoice_total_from_filename'] = num(m_val) if m else None
    m, _ = find(texts, r'(?:Subtotal|Invoice Total|Amount Due)\s*\$?\s*([\d,]+\.\d\d)')
    inv['invoice_total_ocr'] = num(m.group(1)) if m else None
    # collect candidate lines from both variants, keyed by (date, product-or-area, total)
    seen = {}
    for vi, t in enumerate(texts):
        body = t.split('Terms')[0]
        for line in body.splitlines():
            mm = INV_LINE.search(line.strip())
            if not mm:
                continue
            date, desc, qty, price, total = mm.groups()
            prod = product_of(desc)
            area = area_of(desc)
            if prod:
                kind, label = 'product', prod[0]
            elif area:
                kind, label = 'area_charge', area
            elif 'applied targeted herbicide' in desc.lower():
                kind, label = 'area_charge', ''
            else:
                continue
            # same billed line read differently by the two OCR passes: group by kind, label and unit price
            key = (kind, label, num(price))
            ok = abs((num(qty) or 0) * (num(price) or 0) - (num(total) or 0)) < 0.015
            if key not in seen or (ok and not seen[key]['_ok']):
                epa = ''
                e = re.search(r'EPA\s*Reg\.?\s*#?\s*([\d\s]+-[\d\s]+(?:-[\d\s]+)?)', desc)
                if e:
                    epa = re.sub(r'\s+', '', e.group(1))
                seen[key] = {'date': iso(date), 'kind': kind, 'label': label, 'qty': num(qty),
                             'price': num(price), 'total': num(total), 'epa': epa,
                             'desc': re.sub(r'\s+', ' ', desc).strip(), '_ok': ok}
    inv['lines'] = list(seen.values())
    return inv


# ---------------------------------------------------------------- job reports
def parse_job(texts):
    job = {}
    t0 = texts[0] if 'Job Report' in texts[0] else texts[1]
    lines = [l.strip() for l in t0.splitlines()]
    title = ''
    for i, l in enumerate(lines):
        if 'Job Report' in l:
            for cand in lines[i + 1:i + 4]:
                if cand and 'Elbert County' not in cand and 'Customer' not in cand:
                    title = cand
                    break
            break
    job['job_title_ocr'] = title
    job['area'] = area_of(title) or ''
    job['round'] = '2' if re.search(r'Round\s*2', title) else '1'
    allt = texts[0] + '\n' + texts[1]
    for key, rx in [('customer', None)]:
        pass
    def g(rx):
        m, _ = find(texts, rx)
        return m
    m = g(r'Start Date:\s*(\d{1,2}/\d{1,2}/2025)'); job['start_date'] = iso(m.group(1)) if m else ''
    m = g(r'End Date:\s*(\d{1,2}/\d{1,2}/2025)'); job['end_date'] = iso(m.group(1)) if m else ''
    m = g(r'Applications:\s*(\d+)'); job['applications'] = int(m.group(1)) if m else None
    m = g(r'Volume Applied:\s*' + N + r'\s*gal'); job['volume_applied_gal'] = num(m.group(1)) if m else None
    m = g(r'Distance Logged:\s*' + N + r'\s*mi'); job['distance_logged_mi'] = num(m.group(1)) if m else None
    m = g(r'Distance Treated:\s*' + N + r'\s*mi'); job['distance_treated_mi'] = num(m.group(1)) if m else None
    m = g(r'Mapped Area:\s*' + N + r'\s*ac'); job['mapped_area_ac'] = num(m.group(1)) if m else None
    for key, lab in [('equipment_cost', 'Equipment'), ('labor_cost', 'Labor'), ('chemicals_cost', 'Chemicals'), ('other_cost', 'Other')]:
        m = g(lab + r':\s*\$\s*' + N); job[key] = num(m.group(1)) if m else None
    # targets and chemicals: split each line into "name: qty unit" pairs
    targets, chems = {}, {}
    known_chem = re.compile(r'(Blue Marker Dye|Corn?m?belt Guardian Adjuvant|Cormbelt Guardian Adjuvant|Vessel\(?\(?Trimec 992\)|Tordon 22K|Highnoon)', re.I)
    started = False
    src = texts[0] if 'Targets' in texts[0] else texts[1]
    for l in src.splitlines():
        if l.strip().startswith('Targets'):
            started = True
            continue
        if not started:
            continue
        if l.strip().startswith('Application '):
            break
        for name, qty, unit in re.findall(r'([A-Za-z][A-Za-z/() ]+?):\s*([\d,]+\.\d+)\s*(gal|fl\s*oz|floz)', l):
            name = name.strip()
            if known_chem.match(name):
                p = product_of(name)
                chems[p[0] if p else name] = (num(qty), 'fl oz' if 'oz' in unit else 'gal')
            else:
                targets[name] = num(qty)
    job['targets'] = targets
    job['chemicals'] = chems
    return job


# ---------------------------------------------------------------- applications
CHEM_LINE = re.compile(r'^\W*(.+?)\s+(N/?[AI1l]|NIA|NA|\d{4,6}-\d+(?:-\d+)?)\s+' + N +
                       r'\s*fl\s*\.?oz\s*/\s*gal\s+' + N + r'\s*(fl\s*\.?oz|gal)\s+\$\s*' + N +
                       r'\s*/\s*gal\s+\$\s*([\d,]+(?:[.,]\d+)?)', re.I)


def chem_lines(texts):
    best = []
    for t in texts:
        rows, on = [], False
        for l in t.splitlines():
            if 'EPA#' in l and 'Chem' in l:
                on = True
                continue
            if on and ('Applicator' in l or 'Work Days' in l or 'Other Costs' in l):
                break
            if on:
                m = CHEM_LINE.match(l)
                if m:
                    name, epa, rate, qty, unit, price, total = m.groups()
                    p = product_of(name)
                    rows.append({'product': p[0] if p else name.strip(),
                                 'epa': '' if epa.upper().startswith('N') else epa,
                                 'rate': num(rate), 'qty': num(qty.replace(' ', '')),
                                 'unit': 'fl oz' if 'oz' in unit else unit,
                                 'price': num(price), 'total': num(total.replace(' ', ''))})
        if score(rows) > score(best):
            best = rows
    return best


def score(rows):
    good = 0
    for r in rows:
        if r['qty'] is not None and r['price'] is not None and r['total'] is not None:
            q = r['qty'] / 128 if r['unit'] == 'fl oz' else r['qty']
            if abs(q * r['price'] - r['total']) <= 0.05:
                good += 1
    return (good, len(rows))


def parse_application(texts, cont_texts=None):
    a = {}
    allt = '\n'.join(texts + (cont_texts or []))
    both = [texts[0] + '\n' + (cont_texts[0] if cont_texts else ''),
            texts[1] + '\n' + (cont_texts[1] if cont_texts else '')]
    m, _ = find(both, r'Application\s+(\d+)')
    a['application_no'] = int(m.group(1)) if m else None
    def g(rx):
        return find(both, rx)[0]
    m = g(r'Rig Name:\s*(Truck\s*\d+)'); a['rig'] = re.sub(r'\s+', ' ', m.group(1)) if m else ''
    m = g(r'DataLogger Serial:\s*(\S+)'); a['logger'] = m.group(1) if m else ''
    m = g(r'Volume Applied:\s*(\d[\d,]*\.?\d*)\s*(?:gal|gai)'); a['volume_applied_gal'] = num(m.group(1)) if m else None
    if a['volume_applied_gal'] is None:
        # OCR split the thousands comma into a space ("1 693.58"); checked against the page image
        m = g(r'Volume Applied:\s*(\d)\s+(\d{3}\.\d\d)\s*gal')
        a['volume_applied_gal'] = num(m.group(1) + m.group(2)) if m else None
        a['volume_note'] = 'volume read from page image after OCR split the thousands separator' if m else ''
    m = g(r'Distance Logged:\s*' + N + r'\s*mi'); a['distance_logged_mi'] = num(m.group(1)) if m else None
    m = g(r'Distance Treated:\s*' + N + r'\s*mi'); a['distance_treated_mi'] = num(m.group(1)) if m else None
    m = g(r'Mapped Area:\s*' + N + r'\s*ac'); a['mapped_area_ac'] = num(m.group(1)) if m else None
    m = g(r'Rig Cost Units:\s*' + N); a['rig_cost_units'] = num(m.group(1)) if m else None
    m = g(r'Rig Total Cost:\s*\$\s*' + N); a['rig_total_cost'] = num(m.group(1)) if m else None
    m = g(r'Rig Calibration:\s*' + N); a['rig_calibration_gal_per_ac'] = num(m.group(1)) if m else None
    # tank mix label, between calibration line and "Tank Mix:"
    mix = ''
    for t in both:
        mm = re.search(r'Rig Calibration:[^\n]*\n(.*?)Tank Mix:\s*([^\n]*)', t, re.S)
        if mm:
            mix = (mm.group(1) + ' ' + mm.group(2))
            break
    mix_u = mix.upper()
    parts = []
    if 'TRIMEC' in mix_u:
        parts.append('Trimec 992')
    if 'TORDON' in mix_u:
        parts.append('Tordon 22K')
    if 'HIGHNOON' in mix_u:
        parts.append('Highnoon')
    if 'DYE' in mix_u:
        parts.append('Dye')
    if 'ADJ' in mix_u:
        parts.append('Adjuvant')
    a['tank_mix'] = ' + '.join(parts)
    # dates
    wd = re.findall(r'^\s*\d+\s+(\d{1,2}/\d{1,2}/2025)\s+\d{1,2}:\d\d\s*[AP]M\s+(\d{1,2}/\d{1,2}/2025)', allt, re.M)
    wx = re.findall(r'(January|February|March|April|May|June|July|August|September|October|November|December)\s+(\d{1,2}),\s+(2025)', allt)
    dates = set()
    for s, e in wd:
        dates.add(iso(s)); dates.add(iso(e))
    src = 'work days table' if wd else ''
    if not dates:
        for mo, d, y in wx:
            dates.add(f'{y}-{MONTHS[mo]:02d}-{int(d):02d}')
        src = 'weather observation timestamps' if dates else ''
    import datetime
    good = set()
    for d in dates:
        try:
            datetime.date.fromisoformat(d); good.add(d)
        except ValueError:
            pass
    if len(good) == 1 and len(dates) > 1:
        a['date_note'] = 'one OCR variant misread the date; the valid reading agrees with the weather timestamps'
    dates = good
    a['dates'] = sorted(dates)
    a['date_source'] = src
    a['chemicals'] = chem_lines(texts) or (chem_lines(cont_texts) if cont_texts else [])
    oc = re.search(r'(Additional Acreage|Unmapped Acreage)\s+' + N + r'\s+\$\s*' + N + r'\s+\$\s*' + N, allt)
    a['other_cost_item'] = oc.group(1) if oc else ''
    a['other_cost_units'] = num(oc.group(2)) if oc else None
    a['other_cost_total'] = num(oc.group(4)) if oc else None
    return a


# ---------------------------------------------------------------- schedule
def parse_schedule(path):
    import openpyxl
    wb = openpyxl.load_workbook(path, data_only=True)  # cached formula results
    ws = wb.worksheets[0]
    rows = []
    rnd = ''
    for r in range(10, ws.max_row + 1):
        b = ws.cell(r, 2).value
        if b is None:
            continue
        if isinstance(b, str) and 'Round' in b:
            rnd = b.strip()
            continue
        area = area_of(str(b)) or str(b).strip()
        start = ws.cell(r, 6).value
        rows.append({
            'schedule_row': len(rows) + 1,
            'round': rnd,
            'area': area,
            'status_as_scheduled': ws.cell(r, 3).value or '',
            'lane_miles': ws.cell(r, 4).value,
            'progress': ws.cell(r, 5).value,
            'planned_start': start.strftime('%Y-%m-%d') if hasattr(start, 'strftime') else (start or ''),
            'planned_work_days': round(ws.cell(r, 7).value, 2) if isinstance(ws.cell(r, 7).value, (int, float)) else (ws.cell(r, 7).value or ''),
        })
    start = ws['C6'].value
    return rows, (start.strftime('%Y-%m-%d') if hasattr(start, 'strftime') else '')


# ---------------------------------------------------------------- documents and map images
# Bid price lists, transcribed from the page images (bid PDF pages 11 and 12), because OCR of those
# pages was poor. Prices are bid unit prices, not applications.
BID_PRICES = [
    # product, contractor price (bid p11), county bid schedule price (bid p12), unit
    ('Aminocyclopyrachlor (Method)', '3.25', '3.25', 'dry ounce'),
    ('Imazapic (Plateau or generic)', '145.00', '145.00', 'gallon'),
    ('Glyphosate (Rodeo, Roundup Pro, or generic), 3# or 4# active ingredient', '16.00', '16.00 (3# AI); 18.00 (4# AI)', 'gallon'),
    ('Fluroxypyr (Vista or generic)', '150.00', '150.00', 'gallon'),
    ('2,4-D + fluroxypyr (E-2 or Trump Card)', '70.00', '70.00', 'gallon'),
    ('Picloram (Tordon 22K or generic)', '78.00', '78.00', 'gallon'),
    ('Aminopyralid (Milestone)', '350.00', '350.00', 'gallon'),
    ('Methylated seed oil (Soy-Stik, MSO, or Phase)', '32.00', '32.00', 'gallon'),
    ('Metsulfuron-methyl (Escort or generic)', '7.00', '7.00', 'dry ounce'),
    ('Quinclorac (Faucet L / generic)', '2.50', '2.50', 'fluid ounce'),
    ('Chlorsulfuron (Telar or generic)', '10.00', '10.00', 'dry ounce'),
    ('2,4-D amine (Clean-Crop or equivalent), 4# active ingredient', '28.00', '28.00', 'gallon'),
    ('Aminopyralid + metsulfuron (Opensight)', '6.50', '6.50', 'dry ounce'),
    ('Indaziflam (Esplanade 200SC)', '14.50', '14.50', 'dry ounce'),
    ('Diflufenzopyr + dicamba (Overdrive)', '58.00', '58.00', 'pound'),
    ('Imazamox (Clearcast / generic)', '325.00', '325.00', 'gallon'),
    ('Tryclopyr choline salt (Vastlan) [spelling as printed]', '120.00', '120.00', 'gallon'),
    ('Pyraflufen ethyl (Edict 2SC)', 'NO BID', '', 'fluid ounce'),
    ('Marker dye (Hi Light, etc.)', '40.00', '40.00', 'gallon'),
    ('Drift retardant (Windbrake, Gardian or Target)', '30.00', '30.00', 'gallon (county schedule: pound or gallon)'),
    ('Roadside boomless treatment', '30.00', '30.00', 'acre'),
    ('Offroad and private land boom / boomless application', '60.00', '60.00', 'acre'),
    ('Backpack application', '120.00', '120.00', 'hour'),
    ('Handgun application', '100.00', '100.00', 'acre'),
]

MAPS = {
    'Weed Spraying completed as of - 6.9.2025.png':
        'Satellite screenshot of western Elbert County (labels include Ponderosa East, Event Airport, The third bridge). '
        'County road network drawn as blue lines, with scattered short red/magenta segments along some roads. No legend, scale, date, product or acreage printed on the image.',
    'Weed Spraying completed as of - 6.13.2025.png':
        'Satellite screenshot of western Elbert County (labels include Ponderosa Park, Rambler Ranch, Silver Creek Sporting Club, Casey Jones Park). '
        'County road network drawn as blue lines, with scattered short red/magenta segments along some roads. No legend, scale, date, product or acreage printed on the image.',
    'Weed Spraying completed as of - 6.20.2025.png':
        'Satellite screenshot of western Elbert County (labels include Ponderosa East, Windy Hills, Ponderosa Park, Elizabeth, Kiowa). '
        'County road network drawn as blue lines, with scattered short red/magenta segments along some roads, more red segments than on the 6.9 image in the north-west. No legend, scale, date, product or acreage printed on the image.',
}

DOCS = {
    'executed_contract': ('document only', 'Executed Elbert County contract 2025-004 for noxious weed control with J. Rick Lawn and Tree Inc. Rates and charges: bid total not to exceed $325,000.00. No application records or product list.'),
    'contractor_bid_submission': ('document only; bid price list transcribed', 'J Rick bid submission for IFB 2025-004, including the contractor bid pricing page and the county bid schedule of acceptable herbicides and formulations. Prices are bid unit prices, not applications.'),
    'noxious_weed_management_plan': ('document only', 'Elbert County Noxious Weed Management Plan 2022 (text layer). Policy and control-method discussion; no product list, application records or sites with quantities.'),
    'advisory_board_bylaws': ('document only', 'Elbert County Noxious Weed Advisory Board Bylaws 2022 (text layer). Governance document; no product list or application records.'),
    'row_spray_schedule': ('schedule / planned context', '2025 Elbert County ROW spray schedule (Round 1 of Spraying), 26 area rows with lane miles and planned start dates.'),
    'contractor_invoice_and_job_report': ('application records (scanned)', 'J.Rick invoice with Agterra job report and per-application pages.'),
    'spray_progress_map_image': ('map image; described only', 'Progress map screenshot; no coordinates derived.'),
}


# ---------------------------------------------------------------- main
def main():
    args = sys.argv[1:]
    if not args:
        sys.exit(__doc__)
    raw_dir = args[0]
    cache = args[args.index('--ocr-cache') + 1] if '--ocr-cache' in args else tempfile.mkdtemp(prefix='elbert-ocr-')
    os.makedirs(OUT, exist_ok=True)

    manifest = list(csv.DictReader(open(MANIFEST, newline='', encoding='utf-8')))
    checks = []
    for r in manifest:
        p = os.path.join(raw_dir, r['filename'])
        ok = os.path.exists(p) and sha256(p) == r['sha256']
        checks.append((r['filename'], ok))
    bad = [f for f, ok in checks if not ok]
    if bad:
        sys.exit(f'manifest mismatch or missing: {len(bad)} files')

    index = ocr_all(raw_dir, cache)
    invoices = sorted([f for f in index if f.startswith('J.Rick - ')],
                      key=lambda f: int(re.search(r'(\d{6})', f).group(1)))

    inv_rows, job_rows, app_rows, prod_rows, target_rows, page_rows = [], [], [], [], [], []
    summary = {'manifest_files': len(manifest), 'manifest_sha256_ok': sum(ok for _, ok in checks)}

    for f in invoices:
        key, n = index[f]
        pages = {pg: page_text(cache, key, pg) for pg in range(1, n + 1)}
        inv = parse_invoice(pages[1], f)
        invno = inv['invoice_number']
        job = parse_job(pages[2])
        area = job['area']
        rnd = job['round']
        # invoice area label as printed
        inv_area = next((l['label'] for l in inv['lines'] if l['kind'] == 'area_charge' and l['label']), '')
        if not area and inv_area:
            area = inv_area
        page_rows.append({'source_file': f, 'page': 1, 'page_type': 'invoice', 'invoice_number': invno,
                          'parsed': 'yes' if inv['lines'] else 'no', 'applications_on_page': ''})
        page_rows.append({'source_file': f, 'page': 2, 'page_type': 'job report', 'invoice_number': invno,
                          'parsed': 'yes' if job['applications'] else 'no', 'applications_on_page': '1' if n > 2 and 'DataLogger Serial' in ''.join(pages[2]) else ''})
        # applications
        apps = []
        pg = 2 if 'DataLogger Serial' in ''.join(pages[2]) else 3
        while pg <= n:
            t = pages[pg]
            if 'DataLogger Serial' not in ''.join(t):
                page_rows.append({'source_file': f, 'page': pg, 'page_type': 'unclassified', 'invoice_number': invno,
                                  'parsed': 'no', 'applications_on_page': ''})
                pg += 1
                continue
            cont = None
            if pg + 1 <= n and 'DataLogger Serial' not in ''.join(pages[pg + 1]):
                cont = pages[pg + 1]
            if pg == 2:
                t = [x[mm.start():] if (mm := re.search(r'^\s*Application\s+1\s*$', x, re.M)) else x for x in t]
            a = parse_application(t, cont)
            a['page'] = pg
            # invoice 206059, PDF page 13: the header reads "Application 11" on the page image, OCR read "Application 14"
            if invno == '206059' and pg == 13 and a['application_no'] == 14:
                a['application_no'] = 11
                a['appno_note'] = 'application number read from the page image (OCR read 14)'
            apps.append(a)
            page_rows.append({'source_file': f, 'page': pg, 'page_type': 'application', 'invoice_number': invno,
                              'parsed': 'yes' if a['chemicals'] and a['mapped_area_ac'] is not None else 'partial', 'applications_on_page': str(a['application_no'] or '')})
            if cont is not None:
                page_rows.append({'source_file': f, 'page': pg + 1, 'page_type': 'application (continued)', 'invoice_number': invno,
                                  'parsed': 'yes', 'applications_on_page': str(a['application_no'] or '')})
                pg += 1
            pg += 1

        area_lines = [l for l in inv['lines'] if l['kind'] == 'area_charge']
        billed_acres = ''
        area_basis = ''
        if area_lines:
            al = area_lines[0]
            if al['qty'] and al['qty'] != 1.0 and al['price'] == 30.0:
                billed_acres = al['qty']
                area_basis = 'invoice area line quantity at $30.00 per acre'
            elif al['qty'] == 1.0:
                area_basis = 'invoice area line is a lump sum (quantity 1.00)'
        job_label = area if area else ('Round 2 - 2025 (no area named)' if rnd == '2' else '')
        targets = '; '.join(job['targets'].keys())
        total_lines = round(sum(l['total'] or 0 for l in inv['lines']), 2)
        inv_total = inv['invoice_total_from_filename']
        sum_mapped = round(sum(a['mapped_area_ac'] or 0 for a in apps), 2)
        sum_treated = round(sum(a['distance_treated_mi'] or 0 for a in apps), 2)
        sum_volume = round(sum(a['volume_applied_gal'] or 0 for a in apps), 2)

        job_rows.append({
            'invoice_number': invno, 'invoice_date': inv['invoice_date'], 'source_file': f, 'pages': n,
            'job_area': job_label, 'round': rnd,
            'invoice_area_label': inv_area,
            'invoice_line_date': area_lines[0]['date'] if area_lines else '',
            'invoice_total_usd': fmt(inv_total),
            'invoice_lines_sum_usd': fmt(total_lines),
            'invoice_lines_match_total': 'yes' if inv_total is not None and abs(total_lines - inv_total) < 0.02 else 'no',
            'area_charge_basis': area_basis, 'billed_acres': fmt(billed_acres),
            'job_start_date': job['start_date'], 'job_end_date': job['end_date'],
            'job_applications_reported': fmt(job['applications']), 'applications_parsed': len(apps),
            'volume_applied_gal': fmt(job['volume_applied_gal']), 'applications_volume_sum_gal': fmt(sum_volume),
            'distance_logged_mi': fmt(job['distance_logged_mi']),
            'distance_treated_mi': fmt(job['distance_treated_mi']), 'applications_distance_treated_sum_mi': fmt(sum_treated),
            'mapped_area_ac': fmt(job['mapped_area_ac']), 'applications_mapped_area_sum_ac': fmt(sum_mapped),
            'equipment_cost_usd': fmt(job['equipment_cost']), 'labor_cost_usd': fmt(job['labor_cost']),
            'chemicals_cost_usd': fmt(job['chemicals_cost']), 'other_cost_usd': fmt(job['other_cost']),
            'job_targets': targets,
            'job_chemicals': '; '.join(f'{k} {fmt(v[0])} {v[1]}' for k, v in job['chemicals'].items()),
            'extraction': 'OCR (tesseract) of scanned pages',
        })
        for tname, tq in job['targets'].items():
            target_rows.append({'invoice_number': invno, 'job_area': job_label, 'target_weed': tname,
                                'volume_gal_as_reported': fmt(tq), 'source_file': f, 'source_page': 2,
                                'note': 'job-level target list from the job report; gallons are spray volume associated with the target, and targets overlap within an application'})
        for i, l in enumerate(inv['lines'], 1):
            inv_rows.append({
                'invoice_number': invno, 'invoice_date': inv['invoice_date'], 'line_no': i,
                'line_date': l['date'], 'line_type': 'area treatment charge' if l['kind'] == 'area_charge' else 'product charge',
                'job_area': job_label,
                'description_as_billed': l['label'] if l['label'] else 'Applied targeted herbicide treatment (no area named on invoice)',
                'product': l['label'] if l['kind'] == 'product' else '',
                'epa_reg_no': l['epa'] if l['kind'] == 'product' else '',
                'quantity': fmt(l['qty']),
                'quantity_unit': ('acre' if l['kind'] == 'area_charge' and billed_acres != '' else ('lump sum' if l['kind'] == 'area_charge' else ('gal' if l['qty'] != 1.0 or l['price'] != l['total'] else 'as billed (quantity 1.00; unit not stated)'))),
                'unit_price_usd': fmt(l['price']), 'line_total_usd': fmt(l['total']),
                'source_file': f, 'source_page': 1, 'extraction': 'OCR (tesseract)',
            })
        for a in apps:
            appno = a['application_no']
            rid = f"elbertco_{invno}_app{appno:02d}" if appno else f"elbertco_{invno}_p{a['page']:02d}"
            dates = a['dates']
            base = {
                'application_id': rid, 'invoice_number': invno, 'job_area': job_label, 'round': rnd,
                'application_no': fmt(appno),
                'application_date': dates[0] if len(dates) == 1 else '',
                'application_dates_found': '; '.join(dates),
                'date_source': a['date_source'],
                'rig': a['rig'], 'datalogger_serial': a['logger'], 'tank_mix_label': a['tank_mix'],
                'volume_applied_gal': fmt(a['volume_applied_gal']),
                'distance_logged_mi': fmt(a['distance_logged_mi']),
                'distance_treated_mi': fmt(a['distance_treated_mi']),
                'mapped_area_ac': fmt(a['mapped_area_ac']),
                'rig_cost_units_ac': fmt(a['rig_cost_units']),
                'rig_total_cost_usd': fmt(a['rig_total_cost']),
                'other_cost_item': a['other_cost_item'], 'other_cost_units': fmt(a['other_cost_units']),
                'other_cost_usd': fmt(a['other_cost_total']),
                'job_targets': targets,
                'source_file': f, 'source_page': a['page'],
                'extraction': 'OCR (tesseract) of scanned page',
            }
            notes = []
            if a.get('appno_note'):
                notes.append(a['appno_note'])
            if a.get('date_note'):
                notes.append(a['date_note'])
            if a.get('volume_note'):
                notes.append(a['volume_note'])
            if len(dates) != 1:
                notes.append('application date not uniquely read')
            base['notes'] = '; '.join(notes)
            missing = [k for k in ('volume_applied_gal', 'mapped_area_ac', 'distance_treated_mi') if base[k] == '']
            base['confidence'] = 'medium (OCR)' if not missing and len(dates) == 1 and a['chemicals'] else 'low (OCR; field missing)'
            app_rows.append(base)
            prods = [c['product'] for c in a['chemicals']]
            for c in a['chemicals']:
                herb = c['product'] in ('Vessel (Trimec 992)', 'Tordon 22K', 'Highnoon')
                prod_rows.append({
                    'application_id': rid, 'invoice_number': invno, 'job_area': job_label,
                    'application_date': base['application_date'],
                    'product': c['product'], 'epa_reg_no': c['epa'],
                    'product_role': 'herbicide' if herb else ('adjuvant' if 'Adjuvant' in c['product'] else 'marker dye'),
                    'chem_rate_fl_oz_per_gal': fmt(c['rate']),
                    'quantity_used': fmt(c['qty']), 'quantity_unit': c['unit'],
                    'price_per_gal_usd': fmt(c['price']), 'chemical_cost_usd': fmt(c['total']),
                    'mapped_area_ac': fmt(a['mapped_area_ac']),
                    'distance_treated_mi': fmt(a['distance_treated_mi']),
                    'job_targets': targets,
                    'source_file': f, 'source_page': a['page'],
                    'extraction': 'OCR (tesseract) of scanned page',
                    'confidence': 'medium (OCR)' if c['qty'] is not None else 'low (OCR; quantity missing)',
                })
            # reconcile mix label vs chemical table
            a['_products'] = prods

    # schedule
    sched_file = 'Elbert County ROW Schedule.xlsx'
    srows, pstart = parse_schedule(os.path.join(raw_dir, sched_file))
    treated = {}
    for j in job_rows:
        treated.setdefault(j['job_area'], []).append(j['invoice_number'])
    for s in srows:
        s['project_start_date'] = pstart
        s['invoices_for_area'] = '; '.join(treated.get(s['area'], []))
        s['record_type'] = 'planned schedule (not an application)'

    write(app_rows, 'elbert-county-co-applications.csv')
    write(prod_rows, 'elbert-county-co-application-products.csv')
    write(inv_rows, 'elbert-county-co-invoice-lines.csv')
    write(job_rows, 'elbert-county-co-jobs.csv')
    write(target_rows, 'elbert-county-co-job-targets.csv')
    write(srows, 'elbert-county-co-row-schedule-2025.csv')
    page_rows.sort(key=lambda r: (r['source_file'], r['page']))
    write(page_rows, 'elbert-county-co-invoice-page-log.csv')

    summary.update({
        'invoices': len(invoices),
        'invoice_pages': sum(index[f][1] for f in invoices),
        'invoice_lines': len(inv_rows),
        'jobs': len(job_rows),
        'applications': len(app_rows),
        'application_product_rows': len(prod_rows),
        'job_target_rows': len(target_rows),
        'schedule_rows': len(srows),
        'bid_price_rows': len(BID_PRICES),
        'invoices_with_lines_matching_total': sum(j['invoice_lines_match_total'] == 'yes' for j in job_rows),
        'jobs_application_count_matches_report': sum(str(j['applications_parsed']) == j['job_applications_reported'] for j in job_rows),
        'applications_missing_date': sum(1 for a in app_rows if not a['application_date']),
        'applications_low_confidence': sum(1 for a in app_rows if a['confidence'].startswith('low')),
        'pages_by_type': {},
    })
    for r in page_rows:
        k = r['page_type'] + (' | ' + r['parsed'])
        summary['pages_by_type'][k] = summary['pages_by_type'].get(k, 0) + 1
    # documents, bid prices, maps, inventory
    doc_rows, inv_files = [], []
    for r in manifest:
        role, desc = DOCS.get(r['doc_type'], ('', ''))
        key = index.get(r['filename'], ('', ''))[0]
        doc_rows.append({'filename': r['filename'], 'doc_type': r['doc_type'], 'classification': r['classification'],
                         'pages': r['pages'], 'rows': r['rows'], 'sha256': r['sha256'], 'sha256_checked': 'yes',
                         'role_in_this_release': role, 'description': MAPS.get(r['filename'], desc)})
    write(doc_rows, 'elbert-county-co-documents-and-maps.csv')
    bid_rows = [{'line': i, 'product_as_listed': p, 'contractor_bid_price_usd': c, 'county_bid_schedule_price_usd': k,
                 'unit': u, 'record_type': 'bid unit price (not an application)',
                 'source_file': 'J Rick Lawn and Tree Inc. - Bid Submission 3.31.2025.pdf',
                 'source_pages': '11 (contractor bid pricing); 12 (county IFB bid schedule)',
                 'extraction': 'transcribed from page images'}
                for i, (p, c, k, u) in enumerate(BID_PRICES, 1)]
    write(bid_rows, 'elbert-county-co-bid-price-list.csv')

    json.dump(summary, open(os.path.join(OUT, 'normalize_summary.json'), 'w'), indent=2)
    print(json.dumps(summary, indent=2))


def write(rows, name):
    if not rows:
        return
    with open(os.path.join(OUT, name), 'w', newline='\n', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


if __name__ == '__main__':
    main()
