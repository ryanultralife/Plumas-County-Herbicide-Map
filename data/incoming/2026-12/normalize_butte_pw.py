#!/usr/bin/env python3
"""Butte County Public Works: yearly roadside spray lists by road name and district, 2020-2025.

Input: the yearly "Spray List Road Names All Dist's" workbooks for 2020, 2021, 2022, 2023 and 2025
(no 2024 workbook was released) and the CAL FIRE grant emergency escape routes workbook.
The 2022-named workbook is byte-identical to the 2021 workbook; it is read once, as 2021.

Only these six workbooks are read. The other files of the release (permit documents, no-spray
agreements, the no-spray list, an image and a scanned report) are address-level and are not read,
named or derived from here.

Outputs (data/incoming/2026-12/butte-pw/):
  butte-pw-road-segments-2020-2025.csv   one row per listed road segment (or CSA feature) per list
  butte-pw-road-dates-2020-2025.csv      one row per date entry on those segments
  normalize_summary.json

The lists give road names, county road numbers, from/to cross streets, miles and dates. They carry
no product, quantity, acres or pounds, so nothing here can become a pounds record.

Privacy:
  * road-name cells in the 2023 and 2025 lists carry do-not-spray annotations that name street
    numbers or a property ("(DNS) Address: ..."). Everything from "(DNS)" / "Address:" on is
    removed; only a dns_flag is kept;
  * date cells that carry crew initials are reduced to the date; the initials are dropped;
  * workbook author metadata is not read.

Usage (from the repo root):
    python data/incoming/2026-12/normalize_butte_pw.py <raw folder>
"""
import os, sys, csv, json, re, hashlib, datetime, collections
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'butte-pw')

LISTS = {2020: '2020_Spray_List_Road_Names_All_Dist_s.xlsx',
         2021: '2021_Spray_List_Road_Names_All_Dist_s.xlsx',
         2023: '2023_Spray_List_Road_Names_All_Dist_s.xlsx',
         2025: '2025_Spray_List_Road_Names_All_Dist_s.xlsx'}
DUP_2022 = '2022_Spray_List_Road_Names_All_Dist_s.xlsx'
CALFIRE = 'Cal_Fire_Emergency_Escape_Routes.xlsx'


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def s(v):
    if v is None:
        return ''
    if isinstance(v, float) and v.is_integer():
        v = int(v)
    return ' '.join(str(v).split())


# ---------------------------------------------------------------- road names
def split_name(raw):
    """Return (road_name, no_spray_flag, dns_flag, cal_fire_flag, address_removed, alias_note)."""
    t = s(raw)
    no_spray = dns = cf = addr = 0
    note = ''
    m = re.search(r'\(\s*DNS\b|\bDNS agreement\b|Address\s*:', t, re.I)
    if m:
        dns = 1
        if re.search(r'Address\s*:', t, re.I):
            addr = 1
        t = t[:m.start()]
    if re.search(r'\(\s*NO SPRAY\s*\)', t, re.I):
        no_spray = 1
        t = re.sub(r'\(\s*NO SPRAY\s*\)', '', t, flags=re.I)
    if re.search(r'\(\s*Cal Fire\s*\)', t, re.I):
        cf = 1
        t = re.sub(r'\(\s*Cal Fire\s*\)', '', t, flags=re.I)
    t = ' '.join(t.split())
    if re.search(r'Forest Hwy 171', t):
        note = 'source adds "Forest Hwy 171"'
        t = re.sub(r'\s*Forest Hwy 171', '', t).strip()
    return t, no_spray, dns, cf, addr, note


# ---------------------------------------------------------------- dates
MONTHS_OK = range(1, 13)


def mk(y, m, d):
    y = int(y)
    if y < 100:
        y += 2000
    try:
        return datetime.date(y, int(m), int(d)).isoformat()
    except ValueError:
        return None


def parse_date_cell(v):
    """Return list of dicts: date, date_end, district_tag, kind, raw_note.
    kind: date | range | text | unparsed. Never guesses a malformed date."""
    if v is None or s(v) == '':
        return []
    if isinstance(v, datetime.datetime):
        return [dict(date=v.date().isoformat(), date_end='', district_tag='', kind='date', raw_note='')]
    if isinstance(v, (int, float)) and 1990 < v < 2100:
        return [dict(date='', date_end='', district_tag='', kind='text', raw_note=f'year only: {int(v)}')]
    t = s(v)
    tag = ''
    m = re.search(r'\(\s*(D\d)\s*\)', t)
    if m:
        tag = m.group(1)
        t = (t[:m.start()] + t[m.end():]).strip()
    initials = 0
    m = re.search(r'\s+[A-Z]{2}\s*&\s*[A-Z]{2}$', t)
    if m:
        initials = 1
        t = t[:m.start()].strip()
    out = []
    # range like 1/14-1/15/21 or 3/25-4/1/2021
    m = re.fullmatch(r'(\d{1,2})/(\d{1,2})\s*-\s*(\d{1,2})/(\d{1,2})/(\d{2,4})', t)
    if m:
        a = mk(m.group(5), m.group(1), m.group(2)); b = mk(m.group(5), m.group(3), m.group(4))
        if a and b:
            return [dict(date=a, date_end=b, district_tag=tag, kind='range', raw_note='')]
    # two dates like 1/27 & 1/28/25
    m = re.fullmatch(r'(\d{1,2})/(\d{1,2})\s*&\s*(\d{1,2})/(\d{1,2})/(\d{2,4})', t)
    if m:
        a = mk(m.group(5), m.group(1), m.group(2)); b = mk(m.group(5), m.group(3), m.group(4))
        if a and b:
            return [dict(date=a, date_end='', district_tag=tag, kind='date', raw_note='one of two dates in one cell'),
                    dict(date=b, date_end='', district_tag=tag, kind='date', raw_note='one of two dates in one cell')]
    m = re.fullmatch(r'(\d{1,2})/(\d{1,2})/(\d{2,4})', t)
    if m:
        a = mk(m.group(3), m.group(1), m.group(2))
        if a:
            return [dict(date=a, date_end='', district_tag=tag, kind='date',
                         raw_note='crew initials removed' if initials else '')]
    # malformed numeric strings: keep as delivered, do not guess
    if re.search(r'\d/\d', t) or re.fullmatch(r'[\d/\-]+', t):
        return [dict(date='', date_end='', district_tag=tag, kind='unparsed', raw_note=f'as delivered: {t}')]
    return [dict(date='', date_end='', district_tag=tag, kind='text', raw_note=f'as delivered: {t}')]


# ---------------------------------------------------------------- sheet walking
TITLE_RX = re.compile(r'(spray list|sprayed|cal fire|brushing list|escape routes)', re.I)


def is_header(row):
    vals = [s(v) for v in row]
    return 'Road Name' in vals or any(v in ('OPEN DITCHES', 'LEVEES', 'DETENTION PONDS') for v in vals)


def walk(ws):
    """Yield (row_number, section_title, header_map, row_values)."""
    section = ''
    hdr = None
    feature = ''
    rows = [list(r) for r in ws.iter_rows(values_only=True)]
    # left-bank levee rows sit under a vertically merged name / CSA # cell: carry the merged value down
    for m in ws.merged_cells.ranges:
        if m.min_col == m.max_col and m.max_row > m.min_row:
            top = rows[m.min_row - 1][m.min_col - 1]
            for rr in range(m.min_row + 1, m.max_row + 1):
                if rows[rr - 1][m.min_col - 1] is None:
                    rows[rr - 1][m.min_col - 1] = top
    for i, row in enumerate(rows, 1):
        vals = [s(v) for v in row]
        nonempty = [v for v in vals if v]
        if not nonempty:
            continue
        if is_header(row):
            if hdr is not None:
                section = ''    # repeated header with no title above it: section not stated
            hdr = {}
            for j, v in enumerate(vals):
                if v:
                    hdr.setdefault(v, []).append(j)
            if vals and vals[0] in ('OPEN DITCHES', 'LEVEES', 'DETENTION PONDS'):
                feature = vals[0].lower().replace(' ', '_')
            elif len(vals) > 1 and vals[1] in ('OPEN DITCHES', 'LEVEES', 'DETENTION PONDS'):
                feature = vals[1].lower().replace(' ', '_')
            yield ('header', i, section, feature, hdr, row)
            continue
        # title rows: a single text cell naming a list/section, no road number / miles
        if len(nonempty) == 1 and TITLE_RX.search(nonempty[0]) and not nonempty[0].startswith('*'):
            section = nonempty[0]
            hdr = None          # a new titled block: its own header row follows
            continue
        if hdr is None:
            continue
        yield ('row', i, section, feature, hdr, row)


def col(hdr, name):
    for k, v in hdr.items():
        if k.lower().startswith(name.lower()):
            return v
    return []


def main(raw):
    os.makedirs(OUT, exist_ok=True)
    summary = collections.OrderedDict()
    hashes = {y: sha(os.path.join(raw, f)) for y, f in LISTS.items()}
    h22 = sha(os.path.join(raw, DUP_2022))
    summary['sha256'] = {LISTS[y]: hashes[y] for y in LISTS}
    summary['sha256'][DUP_2022] = h22
    summary['sha256'][CALFIRE] = sha(os.path.join(raw, CALFIRE))
    summary['file_2022_identical_to_2021'] = h22 == hashes[2021]
    if h22 != hashes[2021]:
        print('WARNING: 2022 file differs from 2021; review before continuing', file=sys.stderr)

    seg_rows, date_rows = [], []
    stats = collections.OrderedDict()

    def add_segment(list_year, source, sheet, section, district, activity, feature, src_row, name_raw,
                    road_no, frm, to, miles, priority, date_cells):
        name, ns, dns, cf, addr, note = split_name(name_raw)
        if 'cal fire' in section.lower():
            cf = 1
        seg_id = f'{source}-{len(seg_rows) + 1:04d}'
        miles_s = s(miles)
        star = 1 if miles_s == '*' else 0
        if star:
            miles_s = ''
        rec = collections.OrderedDict(
            segment_id=seg_id, list_year=list_year, source=source, sheet=sheet.strip(), section=section,
            district=district, activity=activity, feature_type=feature, source_row=src_row,
            priority=s(priority), road_name=name, road_number=s(road_no), from_cross=s(frm), to_cross=s(to),
            miles=miles_s, miles_star=star, no_spray_flag=ns, dns_flag=dns, cal_fire_flag=cf,
            address_annotation_removed=addr, name_note=note)
        n_dates = 0
        years = set()
        for role, v in date_cells:
            for d in parse_date_cell(v):
                n_dates += 1
                date_rows.append(collections.OrderedDict(
                    segment_id=seg_id, list_year=list_year, source=source, sheet=sheet.strip(),
                    district=district, activity=activity, road_name=name, road_number=s(road_no),
                    date_role=role, date=d['date'], date_end=d['date_end'], district_tag=d['district_tag'],
                    entry_kind=d['kind'], note=d['raw_note']))
                if d['date']:
                    years.add(d['date'][:4])
        rec['district_tags'] = '|'.join(sorted({d['district_tag'] for d in date_rows if d['segment_id'] == seg_id and d['district_tag']}))
        rec['district_tags'] = '|'.join(sorted({d['district_tag'] for d in date_rows if d['segment_id'] == seg_id and d['district_tag']}))
        rec['date_entries'] = n_dates
        rec['date_years'] = '|'.join(sorted(years))
        seg_rows.append(rec)

    # ---------------- yearly lists
    for year, fn in LISTS.items():
        wb = openpyxl.load_workbook(os.path.join(raw, fn), data_only=True)
        for ws in wb.worksheets:
            title = ws.title.strip()
            m = re.search(r'(?:District|D)\s*(\d)', title)
            sheet_district = f'D{m.group(1)}' if m else ''
            if 'Brush' in title or 'AFWD' in title:
                activity = 'brushing'
            else:
                activity = 'spray'
            escape = 'Escape' in title
            for kind, i, section, feature, hdr, row in walk(ws):
                if kind == 'header':
                    continue
                vals = list(row)
                pri_cols = col(hdr, 'Pri')
                name_cols = col(hdr, 'Road Name') or col(hdr, 'OPEN') or col(hdr, 'LEVEE') or col(hdr, 'DETENTION')
                # CSA header row holds the feature label in the first column
                if not name_cols:
                    continue
                nc = name_cols[0]
                name = vals[nc] if nc < len(vals) else None
                if s(name) == '' or s(name).startswith('*') or s(name).lower().startswith('total'):
                    continue
                rn = col(hdr, "Road #'s") or col(hdr, 'CSA')
                road_no = vals[rn[0]] if rn and rn[0] < len(vals) else None
                fc, tc, mc = col(hdr, 'From'), col(hdr, 'To'), col(hdr, 'Miles')
                frm = vals[fc[0]] if fc and fc[0] < len(vals) else None
                to = vals[tc[0]] if tc and tc[0] < len(vals) else None
                miles = vals[mc[0]] if mc and mc[0] < len(vals) else None
                priority = vals[pri_cols[0]] if pri_cols else None
                date_cells = []
                last = col(hdr, 'Last Sprayed')
                for j in last:
                    date_cells.append(('last_sprayed', vals[j] if j < len(vals) else None))
                if activity == 'brushing':
                    for key, role in (('Date Start', 'start'), ('Date C/W', 'completed')):
                        for j in col(hdr, key):
                            date_cells.append((role, vals[j] if j < len(vals) else None))
                else:
                    for j in col(hdr, 'Date'):
                        date_cells.append(('date', vals[j] if j < len(vals) else None))
                district = sheet_district
                m2 = re.match(r'D(\d)\b', section)
                if 'Road Spray' in title and m2:
                    district = f'D{m2.group(1)}'   # D7 Road Spray sheet is split into blocks by road district
                if escape:
                    district = 'escape_routes'
                if 'AFWD' in title:
                    district = 'AFWD'
                if 'CSA' in title:
                    district = 'D7'
                ftype = feature if feature else 'road'
                add_segment(year, f'list_{year}', title, section, district, activity, ftype, i, name,
                            road_no, frm, to, miles, priority, date_cells)

    # ---------------- CAL FIRE escape routes
    wb = openpyxl.load_workbook(os.path.join(raw, CALFIRE), data_only=True)
    for ws in wb.worksheets:
        title = ws.title.strip()
        for kind, i, section, feature, hdr, row in walk(ws):
            if kind == 'header':
                continue
            vals = list(row)
            nc = col(hdr, 'Road Name')[0]
            name = vals[nc] if nc < len(vals) else None
            if s(name) == '' or s(name).lower().startswith('total'):
                continue
            rn = col(hdr, "Road #'s")
            road_no = vals[rn[0]] if rn else None
            g = lambda key: (vals[col(hdr, key)[0]] if col(hdr, key) and col(hdr, key)[0] < len(vals) else None)
            pri = g('Pri')
            starts, fins = col(hdr, 'Date Start'), col(hdr, 'Date Finish')
            date_cells = []
            for k, j in enumerate(starts):
                date_cells.append((f'period{k + 1}_start', vals[j] if j < len(vals) else None))
            for k, j in enumerate(fins):
                date_cells.append((f'period{k + 1}_finish', vals[j] if j < len(vals) else None))
            add_segment('', 'calfire_escape_routes', title, section, 'escape_routes', 'spray',
                        'road', i, name, road_no, g('From'), g('To'), g('Miles'), pri, date_cells)

    seg_hdr = list(seg_rows[0].keys())
    date_hdr = list(date_rows[0].keys())
    with open(os.path.join(OUT, 'butte-pw-road-segments-2020-2025.csv'), 'w', newline='\n') as f:
        w = csv.DictWriter(f, seg_hdr, lineterminator='\n'); w.writeheader(); w.writerows(seg_rows)
    with open(os.path.join(OUT, 'butte-pw-road-dates-2020-2025.csv'), 'w', newline='\n') as f:
        w = csv.DictWriter(f, date_hdr, lineterminator='\n'); w.writeheader(); w.writerows(date_rows)

    by = collections.OrderedDict()
    for r in seg_rows:
        k = r['source']
        b = by.setdefault(k, collections.Counter())
        b['segments'] += 1
        b[f"activity_{r['activity']}"] += 1
        b[f"feature_{r['feature_type']}"] += 1
        for fl in ('no_spray_flag', 'dns_flag', 'cal_fire_flag', 'address_annotation_removed', 'miles_star'):
            b[fl] += r[fl]
        if r['date_entries']:
            b['segments_with_date_entries'] += 1
    for r in date_rows:
        b = by.setdefault(r['source'], collections.Counter())
        b['date_entries'] += 1
        b[f"entry_{r['entry_kind']}"] += 1
        if r['date']:
            b[f"date_year_{r['date'][:4]}"] += 1
        b[f"role_{r['date_role']}"] += 1
    summary['by_source'] = {k: dict(sorted(v.items())) for k, v in by.items()}
    # the 2025 'D7 Road Spray' sheet against the 2023 one
    def d7(src):
        out = []
        for r in seg_rows:
            if r['source'] == src and r['sheet'] == 'D7 Road Spray':
                ds = [d for d in date_rows if d['segment_id'] == r['segment_id']]
                out.append((r['road_name'].upper(), r['road_number'], r['from_cross'].upper(), r['to_cross'].upper(), r['miles'],
                            sorted((d['date'] or d['note']) for d in ds if d['date_role'] == 'date'),
                            sorted((d['date'] or d['note']) for d in ds if d['date_role'] == 'last_sprayed')))
        return out
    a, b = d7('list_2023'), d7('list_2025')
    same_seg = sum(1 for x, y in zip(a, b) if x[:5] == y[:5])
    carried = sum(1 for x, y in zip(a, b) if x[:5] == y[:5] and y[6] == (x[5] if x[5] else x[6]) and not y[5])
    summary['d7_road_spray_2025_vs_2023'] = {
        'rows_2023': len(a), 'rows_2025': len(b), 'same_segments_in_same_order': same_seg,
        'rows_2025_last_sprayed_equals_2023_date_or_last_sprayed_and_no_2025_dates': carried}
    summary['segments_total'] = len(seg_rows)
    summary['date_entries_total'] = len(date_rows)
    json.dump(summary, open(os.path.join(OUT, 'normalize_summary.json'), 'w'), indent=1)
    print(json.dumps(summary, indent=1))


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '.')
