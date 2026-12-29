#!/usr/bin/env python3
"""Normalize the Cass County, ND Weed Control open-records release (2026-12-22).

Usage:
  python3 normalize_cass_nd_weed_control.py <extracted_release_dir> [--unz <dir_of_extracted_nested_zips>]

<extracted_release_dir> is the "Open Records Spraymapca" folder from the release zip.
Nested .zip archives in the release are extracted once into --unz (same relative layout,
"<path>.zip" -> "<path>/"); if --unz is omitted they are extracted to a temp dir.

Outputs (written next to this script):
  cass-nd-gps-grid-cells.csv        geolocated rows: one row per (applicator org, date, ~0.01 deg cell)
  cass-nd-jj-spray-log-segments.csv J&J Spraying road-segment spray-log rows 2023-2026 (not geolocated)
  cass-nd-file-inventory.csv        per-folder / per-type file counts of the release
  normalize_summary.json            counts used in the README

Privacy: applicator/staff names (APLCTR, USER, APPLICATOR initials), free-text comments,
logger site labels (IFAREA, some of which name private land) and emails are never written.
Requires: pyshp, openpyxl.
"""
import argparse, collections, csv, datetime, glob, hashlib, json, os, re, sys, tempfile, zipfile
import shapefile
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
CELL = 0.01  # degrees (~1.1 km N-S, ~0.75 km E-W at 47 N)

PRODUCTS = {  # product (as written, normalized) -> active ingredient
    'Tordon 22K': 'picloram', 'Freelexx': '2,4-D choline', 'Milestone': 'aminopyralid',
    'Highnoon': 'aminopyralid + florpyrauxifen-benzyl', 'DuraCor': 'aminopyralid + florpyrauxifen-benzyl',
    'Overdrive': 'dicamba + diflufenzopyr', 'Method': 'aminocyclopyrachlor',
    'Roundup QuickPro': 'glyphosate + diquat', 'Plateau': 'imazapic', 'AquaNeat': 'glyphosate',
    'Aqua Star': 'glyphosate', 'Makaze': 'glyphosate', 'Facet L': 'quinclorac',
    'Mec Amine-D': '2,4-D + mecoprop + dicamba',
}
LOGGER_COMMENT_PRODUCTS = [  # county logger CMNTS -> product list (whitelist; other comments dropped)
    (r'milestone', 'Milestone'), (r'to?r[oe]don', 'Tordon 22K'), (r'freelexx', 'Freelexx'),
    (r'highnoon', 'Highnoon'), (r'dura ?core?', 'DuraCor'), (r'overdrive', 'Overdrive'),
    (r'\bmethod\b', 'Method'), (r'quik ?pro', 'Roundup QuickPro'), (r'plateau', 'Plateau'),
    (r'aqua star', 'Aqua Star'), (r'facet', 'Facet L'), (r'me[dc] ?amine', 'Mec Amine-D'),
    (r'makaze', 'Makaze'),
]

def org_for(rel):
    top = rel.split('/')[0]
    if 'J&J' in top:
        return 'J & J Spraying'
    if 'Walker' in top:
        return "Walker's Lawncare LLC"
    return 'Cass County Weed Control'

def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()

def extract_nested(root, unz):
    for z in glob.glob(os.path.join(root, '**', '*.zip'), recursive=True):
        rel = os.path.relpath(z, root)[:-4]
        d = os.path.join(unz, rel)
        if not os.path.isdir(d):
            os.makedirs(d, exist_ok=True)
            with zipfile.ZipFile(z) as zf:
                zf.extractall(d)

def list_shapefiles(root, unz):
    """Return unique (by shp+dbf hash) point/polygon shapefiles with their release-relative path."""
    seen, out, dups = {}, [], []
    for base in (root, unz):
        for f in sorted(glob.glob(os.path.join(base, '**', '*.shp'), recursive=True)):
            h = sha(f) + sha(f[:-4] + '.dbf')
            rel = os.path.relpath(f, base)
            if h in seen:
                dups.append((rel, seen[h])); continue
            seen[h] = rel
            out.append((rel, f))
    return out, dups

def filename_date(rel):
    for s in (os.path.basename(rel), os.path.basename(os.path.dirname(rel)), rel):
        m = re.search(r'(\d\d)-(\d\d)-(\d{4})', s)
        if m:
            return datetime.date(int(m[3]), int(m[1]), int(m[2]))
        m = re.search(r'(?<!\d)(\d{1,2})-(\d{1,2})-(\d\d)(?!\d)', s)
        if m:
            return datetime.date(2000 + int(m[3]), int(m[1]), int(m[2]))
    return None

def parse_gpsd(s):
    try:
        m, d, y = map(int, str(s).split('/'))
        return datetime.date(y, m, d)
    except Exception:
        return None

def products_from_comment(c):
    c = (c or '').lower()
    return [p for rx, p in LOGGER_COMMENT_PRODUCTS if re.search(rx, c)]

def norm_product(p):
    p = re.sub(r'^(Nutrien Solutions|Nutrien|Wilbur-Ellis)\s*-\s*', '', p.strip())
    low = p.lower()
    for k in PRODUCTS:
        if low == k.lower():
            return k
    if low.startswith('tordon'):
        return 'Tordon 22K'
    return p

def parse_cload_info(s):
    out = []
    for part in str(s or '').split(';'):
        m = re.match(r'\s*(.+?)\s*[:\s]\s*([\d.]+) oz/acre(?:[,\s]+([\d.]+) oz applied)?', part)
        if m:
            out.append((norm_product(m[1]), float(m[3]) if m[3] else None))
    return out

CLOAD_NAME_PRODUCT = {'Tordon 22K': ['Tordon 22K'], 'Canada thistle-Milestone': ['Milestone'],
                      'AquaNeat': ['AquaNeat'], 'Tordon-Highnoon': ['Tordon 22K', 'Highnoon'],
                      'Highnoon': ['Highnoon'], 'Hwy Guardrails': ['Roundup QuickPro', 'Plateau']}

def exclusion_reason(rel):
    low = rel.lower()
    if rel.startswith('2022_Cass/_Shapefiles/'):
        return 'reprojected copy of the 2022_Cass job point layers (same points, NAD83 State Plane)'
    if '_sampletestdata' in low:
        return 'sample/test export (subset of the 2021 Walker sections)'
    if 'test' in low:
        return 'logger test file (named test / herbicide test)'
    if rel.startswith(('2024_CassCountyStaff/', 'CassCounty_SprayData/')):
        return 'subset of the "Cass County" section export (same SECTION_IDs)'
    if 'point_type_allsections' in rel:
        return 'three "Test Chemical Load" hose-reel points'
    if rel.endswith('Cass-6-23-20-2A_PT.shp') and '_old_temp_delete' in rel:
        return 'duplicate of 2020_Walker Cass-6-23-20-2A_PT (same points)'
    return None

def signature(pts):
    return collections.Counter((round(p[1], 5), round(p[2], 5)) for p in pts)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('root')
    ap.add_argument('--unz')
    ap.add_argument('--out', default=HERE)
    a = ap.parse_args()
    root = a.root
    unz = a.unz or tempfile.mkdtemp(prefix='cass-nd-unz-')
    extract_nested(root, unz)

    # ---------- inventory ----------
    inv = collections.Counter()
    for base in (root,):
        for dp, dn, fn in os.walk(base):
            for f in fn:
                top = os.path.relpath(dp, base).split('/')[0]
                inv[(top if top != '.' else '(release root)', f.rsplit('.', 1)[-1].lower())] += 1
    with open(os.path.join(a.out, 'cass-nd-file-inventory.csv'), 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow(['folder', 'extension', 'files'])
        for (t, e), n in sorted(inv.items()):
            w.writerow([t, e, n])

    shps, dups = list_shapefiles(root, unz)
    summary = {'unique_shapefiles': len(shps), 'byte_duplicate_shapefiles': len(dups)}
    excluded = collections.Counter()
    cells = {}
    kept_files = []
    logger_sigs = []

    def cell_for(org, date, lat, lon):
        k = (org, date, int(lat // CELL), int(lon // CELL))
        c = cells.get(k)
        if c is None:
            c = cells[k] = {'n': 0, 'slat': 0.0, 'slon': 0.0, 'acres': 0.0, 'has_acres': False,
                            'products': collections.Counter(), 'oz': collections.Counter(),
                            'targets': collections.Counter(), 'kinds': set(), 'files': set(),
                            'date_from_filename': False, 'jobs': set()}
        c['n'] += 1; c['slat'] += lat; c['slon'] += lon
        return c

    for rel, f in shps:
        r = shapefile.Reader(f, encodingErrors='replace')
        if r.shapeTypeName == 'POLYLINE':
            continue  # track lines duplicate the point layers of the same job
        why = exclusion_reason(rel)
        if why:
            excluded[why] += 1; continue
        flds = [x[0] for x in r.fields[1:]]
        org = org_for(rel)
        if 'SECTION_ID' in flds:  # SpraySync spray-section polygons / points
            kind = 'spraysync_sections'
            for sr in r.iterShapeRecords():
                rec = sr.record.as_dict(); sh = sr.shape
                if str(rec.get('CLOAD_NAME')) == 'Test Chemical Load' or 'test' in str(rec.get('JOB_NAME', '')).lower():
                    excluded['section rows labelled Test Chemical Load'] += 1; continue
                if hasattr(sh, 'bbox') and sh.points:
                    b = sh.bbox; lon, lat = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
                elif sh.points:
                    lon, lat = sh.points[0]
                else:
                    continue
                d = rec.get('START_D')
                if not d:
                    continue
                c = cell_for(org, d.isoformat(), lat, lon)
                c['kinds'].add(kind); c['files'].add(rel); c['jobs'].add(str(rec.get('JOB_NAME') or ''))
                if rec.get('ACRES_APPL') is not None:
                    c['acres'] += float(rec['ACRES_APPL']); c['has_acres'] = True
                info = parse_cload_info(rec.get('CLOAD_INFO'))
                if info:
                    for p, oz in info:
                        c['products'][p] += 1
                        if oz: c['oz'][p] += oz
                else:
                    for p in CLOAD_NAME_PRODUCT.get(str(rec.get('CLOAD_NAME')), []):
                        c['products'][p] += 1
                for t in str(rec.get('WEED_NAMES') or '').split(','):
                    if t.strip(): c['targets'][t.strip()] += 1
        else:  # GPS logger points (one point every ~1-2 s along the spray track)
            kind = 'gps_logger_points'
            fd = filename_date(rel)
            recs = [x.as_dict() for x in r.records()]
            pts = []
            for rec in recs:
                lat, lon = rec.get('LAT'), rec.get('LON')
                if not lat or not lon:
                    continue
                gd = parse_gpsd(rec.get('GPSD'))
                from_file = False
                if gd and 2020 <= gd.year <= 2026:
                    d = gd
                elif fd:
                    d = fd; from_file = True
                else:
                    excluded['logger points without a usable date'] += 1; continue
                prods = products_from_comment(rec.get('CMNTS')) if 'CMNTS' in flds else []
                tg = [t.strip() for t in str(rec.get('CMNNAM') or '').split(',') if t.strip()]
                pts.append((d.isoformat(), lat, lon, prods, tg, from_file))
            logger_sigs.append((rel, signature([(p[0], p[1], p[2]) for p in pts]), pts, org, kind))
            continue
        kept_files.append((rel, kind, org))

    # point-level duplicate check among logger files (e.g. copies under other names)
    accepted = []
    for rel, sig, pts, org, kind in logger_sigs:
        dup_of = None
        for arel, asig in accepted:
            inter = sum((sig & asig).values())
            if inter > 0.9 * min(sum(sig.values()), sum(asig.values())):
                dup_of = arel; break
        if dup_of:
            excluded['logger file whose points are contained in another logger file (re-export/subset)'] += 1; continue
        accepted.append((rel, sig))
        kept_files.append((rel, kind, org))
        for date, lat, lon, prods, tg, from_file in pts:
            c = cell_for(org, date, lat, lon)
            c['kinds'].add(kind); c['files'].add(rel)
            if from_file: c['date_from_filename'] = True
            for p in prods: c['products'][p] += 1
            for t in tg: c['targets'][t] += 1

    rows = []
    for (org, date, iy, ix), c in sorted(cells.items(), key=lambda kv: (kv[0][1], kv[0][0], kv[0][2], kv[0][3])):
        prods = sorted(c['products'])
        rows.append({
            'record_id': '', 'date': date, 'year': int(date[:4]), 'operator': org,
            'lat': round(c['slat'] / c['n'], 6), 'lon': round(c['slon'] / c['n'], 6),
            'cell_lat_index': iy, 'cell_lon_index': ix,
            'source_kind': '+'.join(sorted(c['kinds'])),
            'source_points_or_sections': c['n'],
            'acres_applied': round(c['acres'], 4) if c['has_acres'] else '',
            'products': '; '.join(prods),
            'active_ingredients': '; '.join(sorted({PRODUCTS.get(p, '') for p in prods} - {''})),
            'product_oz_applied': '; '.join(f'{p} {c["oz"][p]:.1f} oz' for p in sorted(c['oz'])),
            'targets': '; '.join(sorted(c['targets'])),
            'date_source': 'file name (logger clock date invalid)' if c['date_from_filename'] else 'record',
            'source_files': len(c['files']),
        })
    for i, r_ in enumerate(rows, 1):
        r_['record_id'] = f'cassnd_gps_{i:05d}'
    with open(os.path.join(a.out, 'cass-nd-gps-grid-cells.csv'), 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)

    # ---------- J&J spray logs (road segments) ----------
    logs = [('2023_J&J/2023 SPRAY LOG CASS.xlsx', 2023),
            ('J&J/2024 SPRAY LOG CASS.xlsx', 2024),
            ('J&J/2025 FINAL SPRAY LOG - CASS.xlsx', 2025),
            ('J&J/2026 SPRAY LOG - CASS COUNTY RIGHTS OF WAY.xlsx', 2026)]
    seg_rows = []
    for relp, year in logs:
        ws = openpyxl.load_workbook(os.path.join(root, relp), data_only=True, read_only=True).worksheets[0]
        allrows = list(ws.iter_rows(values_only=True))
        hdr = [str(x).strip() if x is not None else '' for x in allrows[7]]
        units = [str(x).strip() if x is not None else '' for x in allrows[6]]
        # product columns: header row 8 names product, row 7 unit, row 9 says SPRAYED / /ACRE
        sub = [str(x).strip() if x is not None else '' for x in allrows[8]]
        pcols = {}
        for j, h in enumerate(hdr):
            if h and h.upper() not in ('DATE', 'LOCATION', 'START', 'STOP', 'ACRES', 'H2O', 'H20', 'WIND', 'TEMP', 'APPLICATOR', 'UNIT') and sub[j] == 'SPRAYED':
                pcols[j] = (h.title().replace('Highnoon', 'Highnoon'), units[j])
        tcols = [j for j in range(len(hdr)) if hdr[j] == 'acres']
        tnames = [sub[j] for j in tcols]
        n = 0
        for rr in allrows:
            if not isinstance(rr[0], datetime.datetime):
                continue
            n += 1
            prods, amounts = [], []
            for j, (p, u) in pcols.items():
                v = rr[j]
                if isinstance(v, (int, float)) and v > 0:
                    pn = {'Tordon': 'Tordon 22K', 'Freelexx': 'Freelexx', 'Highnoon': 'Highnoon', 'Method': 'Method'}.get(p, p)
                    prods.append(pn); amounts.append(f'{pn} {v:g} {u}')
            juris = {tnames[k]: rr[j] for k, j in enumerate(tcols) if isinstance(rr[j], (int, float))}
            seg_rows.append({
                'record_id': f'cassnd_jjlog_{year}_{n:03d}', 'date': rr[0].date().isoformat(), 'year': year,
                'operator': 'J & J Spraying', 'location_as_logged': str(rr[1]).strip() if rr[1] else '',
                'acres_sprayed': rr[4] if isinstance(rr[4], (int, float)) else '',
                'products': '; '.join(prods),
                'active_ingredients': '; '.join(sorted({PRODUCTS.get(p, '') for p in prods} - {''})),
                'product_amount_applied': '; '.join(amounts),
                'acres_state_row': juris.get('STATE', ''), 'acres_county_row': juris.get('COUNTY', ''),
                'acres_township_row': juris.get('TWNSHP', ''),
                'has_gps_tracks_in_release': 'yes' if year < 2026 else 'no',
                'source_file': relp,
            })
    with open(os.path.join(a.out, 'cass-nd-jj-spray-log-segments.csv'), 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(seg_rows[0].keys())); w.writeheader(); w.writerows(seg_rows)

    by = collections.Counter((r_['operator'], r_['year']) for r_ in rows)
    summary.update({
        'excluded_files': dict(excluded),
        'kept_files': len(kept_files),
        'kept_files_by_kind': dict(collections.Counter(k for _, k, _ in kept_files)),
        'grid_rows': len(rows),
        'grid_rows_by_operator_year': {f'{o} {y}': n for (o, y), n in sorted(by.items())},
        'grid_rows_by_kind': dict(collections.Counter(r_['source_kind'] for r_ in rows)),
        'date_min': min(r_['date'] for r_ in rows), 'date_max': max(r_['date'] for r_ in rows),
        'rows_dated_from_filename': sum(1 for r_ in rows if r_['date_source'] != 'record'),
        'acres_sum_sections': round(sum(r_['acres_applied'] for r_ in rows if r_['acres_applied'] != ''), 1),
        'source_points_or_sections': sum(r_['source_points_or_sections'] for r_ in rows),
        'jj_log_rows': len(seg_rows),
        'jj_log_rows_by_year': dict(collections.Counter(r_['year'] for r_ in seg_rows)),
        'jj_log_acres_by_year': {y: round(sum(r_['acres_sprayed'] or 0 for r_ in seg_rows if r_['year'] == y), 1) for y in (2023, 2024, 2025, 2026)},
    })
    sp = os.path.join(a.out, 'normalize_summary.json')
    if os.path.exists(sp):
        prev = json.load(open(sp))
        if 'handwritten_spray_reports' in prev:
            summary['handwritten_spray_reports'] = prev['handwritten_spray_reports']
    json.dump(summary, open(sp, 'w'), indent=2)
    print(json.dumps(summary, indent=2))

if __name__ == '__main__':
    main()
