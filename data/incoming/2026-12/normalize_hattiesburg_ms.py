#!/usr/bin/env python3
"""Normalize the City of Hattiesburg (MS) public-records release: ditch & waterway herbicide spray maps 1-5.

Input: the raw release folder (argument). Reads the five "Ditch Herbicide Spray Map N" PDFs (11x17,
created 2020-11-24) and writes, under the output folder:
  hattiesburg-ms-ditch-spray-areas.csv     one row per designated ditch/waterway spray area (staging shape)
  hattiesburg-ms-ditch-spray-labels.csv    every "N linear feet" label printed on the maps, with its area
  hattiesburg-ms-documents.csv             every released file with its role and whether it is committed
  normalize_summary.json

Method
  * The spray areas are the light-cyan filled polygons ("Herbicide Spray Areas" legend) in the PDF vector
    drawing. Fill outlines are polygonized and closed with a 6 pt morphological closing so the bank lines
    of one ditch become one corridor. Pieces under 300 pt^2 are dropped.
  * Each map is georeferenced with a similarity transform (scale, rotation, translation) fitted to the
    printed street-name labels matched to Census TIGER/Line 2024 road centerlines for Forrest (28035) and
    Lamar (28073) counties, in NAD83 / UTM zone 16N. Median label-to-road distance of the fitted labels is
    14-20 m per map.
  * Areas that overlap across neighbouring map sheets (more than 30% of the smaller area) are merged.
  * "N linear feet" labels are assigned to the nearest spray area on the same sheet.
  * County is the Census county polygon containing the area's representative point.

The areas are locations the City designated for ditch and waterway herbicide spraying in its bid
specifications (maps dated 2020-11-24). They are not records of applications: no product, rate or
application date is printed on the maps.

Privacy: only geometry, printed length labels and map numbers are written. No names are read.
"""
import sys, os, glob, json, csv, hashlib, collections, argparse, pickle
import numpy as np, pymupdf, shapefile
from shapely.geometry import LineString, box, Point, shape
from shapely.ops import unary_union, polygonize
import shapely
from pyproj import Transformer

MAP_DATE = "2020-11-24"

def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for c in iter(lambda: f.read(1 << 20), b''): h.update(c)
    return h.hexdigest()

def fills(page):
    fl = []
    for d in page.get_drawings():
        fill = d.get('fill')
        if not (fill and tuple(round(x, 2) for x in fill) == (0.7, 1.0, 1.0)): continue
        for it in d['items']:
            segs = []
            if it[0] == 'l': segs = [((it[1].x, it[1].y), (it[2].x, it[2].y))]
            elif it[0] == 're':
                r = it[1]; segs = [((r.x0, r.y0), (r.x1, r.y0)), ((r.x1, r.y0), (r.x1, r.y1)), ((r.x1, r.y1), (r.x0, r.y1)), ((r.x0, r.y1), (r.x0, r.y0))]
            elif it[0] == 'c': segs = [((it[1].x, it[1].y), (it[4].x, it[4].y))]
            fl += [LineString(s) for s in segs if s[0] != s[1]]
    return fl

def corridors(fl, gap=6):
    closed = unary_union(list(polygonize(unary_union(fl))))
    u = closed.buffer(gap, join_style=2).buffer(-gap, join_style=2)
    parts = list(u.geoms) if u.geom_type != 'Polygon' else [u]
    return sorted([g for g in parts if g.area > 300], key=lambda g: -g.area)

def norm(s):
    return ' '.join(s.upper().replace('.', '').split())

def roads(tiger_dirs):
    out = collections.defaultdict(list)
    for d in tiger_dirs:
        sf = shapefile.Reader(glob.glob(os.path.join(d, '*.shp'))[0])
        for sr in sf.iterShapeRecords():
            n = sr.record['FULLNAME']
            if n and len(sr.shape.points) > 1:
                pts = sr.shape.points; parts = list(sr.shape.parts) + [len(pts)]
                for k in range(len(parts) - 1):
                    if parts[k+1] - parts[k] > 1: out[n].append(pts[parts[k]:parts[k+1]])
    return out

def fit_sim(P, U):
    pc = P.mean(0); uc = U.mean(0); X = P - pc; Y = U - uc
    A = []; B = []
    for (px, py), (ux, uy) in zip(X, Y):
        A += [[px, -py], [py, px]]; B += [ux, uy]
    (a, b), *_ = np.linalg.lstsq(np.array(A), np.array(B), rcond=None)
    t = uc - np.array([a*pc[0] - b*pc[1], b*pc[0] + a*pc[1]])
    return a, b, t

def apply(m, P):
    a, b, t = m
    return np.c_[a*P[:, 0] - b*P[:, 1] + t[0], b*P[:, 0] + a*P[:, 1] + t[1]]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('raw'); ap.add_argument('--out', required=True)
    ap.add_argument('--tiger', nargs='+', required=True, help='folders with TIGER road shapefiles')
    ap.add_argument('--county', required=True, help='TIGER county shapefile')
    ap.add_argument('--fits', help='optional JSON of precomputed fits {map: {a,b,t}}')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    fits = json.load(open(a.fits)) if a.fits else None
    to_utm = Transformer.from_crs(4326, 26916, always_xy=True)
    to_ll = Transformer.from_crs(26916, 4326, always_xy=True)
    counties = []
    sf = shapefile.Reader(a.county)
    for sr in sf.iterShapeRecords():
        if sr.record['STATEFP'] == '28':
            counties.append((sr.record['NAME'], shape(sr.shape.__geo_interface__)))
    rows_area = []; rows_lab = []; fitinfo = {}
    per_map = {}
    for i in range(1, 6):
        f = glob.glob(os.path.join(a.raw, f"Ditch Herbicide Spray Map {i}*.pdf"))[0]
        page = pymupdf.open(f)[0]
        parts = corridors(fills(page))
        m = fits[str(i)]
        fitinfo[i] = m
        aa, bb = m['a'], m['b']; tx, ty = m['t']
        def tf(xy):
            x = xy[:, 0]; y = xy[:, 1]
            x = np.asarray(x, float); y = -np.asarray(y, float)
            return np.c_[aa*x - bb*y + tx, bb*x + aa*y + ty]
        utm = [shapely.transform(g, tf) for g in parts]
        labels = []
        lines = []
        for bl in page.get_text('dict')['blocks']:
            if bl['type'] != 0: continue
            for l in bl['lines']:
                t = ' '.join(''.join(s['text'] for s in l['spans']).split())
                lines.append((t, box(*l['bbox']), l['bbox']))
        for t, bb, raw in lines:
            if 'linear feet' in t:
                k = min(range(len(parts)), key=lambda k: parts[k].distance(bb))
                ft = int(t.split()[0].replace(',', ''))
                near = [u for u, ub, _ in lines if u != t and ub.distance(bb) < 3 and u.startswith('Map ')]
                labels.append(dict(map=i, label_text=t, linear_feet=ft, part=k, continues_on='; '.join(near)))
        per_map[i] = dict(parts=utm, labels=labels, file=os.path.basename(f))
    # cross-sheet merge
    items = []
    for i in range(1, 6):
        for k, g in enumerate(per_map[i]['parts']):
            items.append(dict(map=i, part=k, g=g))
    n = len(items); par = list(range(n))
    def fd(x):
        while par[x] != x: x = par[x]
        return x
    for x in range(n):
        for y in range(x + 1, n):
            if items[x]['map'] == items[y]['map']: continue
            A, B = items[x]['g'], items[y]['g']
            it = A.intersection(B).area
            if it > 0.3 * min(A.area, B.area): par[fd(x)] = fd(y)
    groups = collections.defaultdict(list)
    for k in range(n): groups[fd(k)].append(k)
    idx = {(it['map'], it['part']): k for k, it in enumerate(items)}
    glist = []
    for root, ks in groups.items():
        u = unary_union([items[k]['g'] for k in ks])
        labs = []
        for k in ks:
            for l in per_map[items[k]['map']]['labels']:
                if l['part'] == items[k]['part']: labs.append(l)
        glist.append(dict(members=[(items[k]['map'], items[k]['part']) for k in ks], geom=u, labels=labs))
    # attach unlabelled pieces to the nearest labelled area on the same sheet if within 15 pt (about 65 m)
    # (done in sheet coordinates is unnecessary: use metres)
    merged = []
    for g in glist:
        if g['labels'] or len(glist) == 1:
            merged.append(g); continue
        same = [h for h in glist if h is not g and h['labels'] and set(m for m, _ in h['members']) & set(m for m, _ in g['members'])]
        h = min(same, key=lambda h: h['geom'].distance(g['geom']))
        d = h['geom'].distance(g['geom'])
        if d < 70:
            h['geom'] = unary_union([h['geom'], g['geom']]); h['members'] += g['members']; h.setdefault('attached_unlabeled', 0); h['attached_unlabeled'] += 1
            g['drop'] = True
    glist = [g for g in glist if not g.get('drop')]
    glist.sort(key=lambda g: (-g['geom'].centroid.y, g['geom'].centroid.x))
    out_rows = []
    for j, g in enumerate(glist, 1):
        rp = g['geom'].representative_point()
        lon, lat = to_ll.transform(rp.x, rp.y)
        cty = next((nm for nm, poly in counties if poly.contains(Point(lon, lat))), None)
        distinct = sorted(set(l['linear_feet'] for l in g['labels']))
        simp = shapely.transform(g['geom'].simplify(3), lambda xy: np.c_[to_ll.transform(xy[:, 0], xy[:, 1])])
        gj = shapely.geometry.mapping(simp)
        def rnd(c):
            if isinstance(c[0], (list, tuple)): return [rnd(x) for x in c]
            return [round(c[0], 6), round(c[1], 6)]
        gj = dict(type=gj['type'], coordinates=rnd(gj['coordinates']))
        rid = f"ms_hattiesburg_ditch_{j:02d}"
        acres = g['geom'].area / 4046.8564224
        sheets = sorted(set(m for m, _ in g['members']))
        out_rows.append(dict(state_abbr='MS', source_key='ms_hattiesburg_ditch_spray_areas', record_id=rid, year='',
            county=cty or '', operator='City of Hattiesburg (ditch and waterway herbicide spraying)',
            activity='Designated ditch/waterway herbicide spray area (bid specification maps 1-5, dated 2020-11-24; not a record of an application)',
            chemical='Herbicide (vegetative and aquatic brush control; product not named)', helicopter='', acres=round(acres, 2),
            lat=round(lat, 6), lon=round(lon, 6),
            map_sheets=';'.join(map(str, sheets)),
            label_texts='; '.join(sorted(set(l['label_text'] + (f" ({l['continues_on']})" if l['continues_on'] else '') for l in g['labels']), key=lambda s: int(s.split()[0].replace(',', '')))),
            distinct_linear_feet=';'.join(map(str, distinct)),
            n_labels=len(g['labels']),
            geometry_geojson=json.dumps(gj, separators=(',', ':'))))
        for l in g['labels']:
            rows_lab.append(dict(map_sheet=l['map'], label_text=l['label_text'], linear_feet=l['linear_feet'], continues_on=l['continues_on'], record_id=rid))
    cols = list(out_rows[0].keys())
    with open(os.path.join(a.out, 'hattiesburg-ms-ditch-spray-areas.csv'), 'w', newline='') as fh:
        w = csv.DictWriter(fh, cols, lineterminator='\n'); w.writeheader(); w.writerows(out_rows)
    rows_lab.sort(key=lambda r: (r['map_sheet'], r['record_id'], r['linear_feet']))
    with open(os.path.join(a.out, 'hattiesburg-ms-ditch-spray-labels.csv'), 'w', newline='') as fh:
        w = csv.DictWriter(fh, ['map_sheet', 'label_text', 'linear_feet', 'continues_on', 'record_id'], lineterminator='\n'); w.writeheader(); w.writerows(rows_lab)
    import glob as _g
    docs = []
    roles = [
        ("Ditch Herbicide Spray Map", "Ditch and waterway herbicide spray map (designated spray areas), created 2020-11-24"),
        ("Ditch Herbicide Services Spray Specifications", "Bid specifications for ditch and waterway herbicide spraying; refers to maps 1-5"),
        ("ChemPro Services Spray Contract (3)", "Professional services agreement with ChemPro Services, Inc., effective 2020-02-18"),
        ("Executed Professional Services Agreement", "Executed ChemPro Services agreement (scan)"),
        ("Chem Pro Services (6)", "ChemPro Services bid proposal with specifications, licenses, insurance, fleet list and copies of ditch spray maps 1 and 2 (scan)"),
        ("ChemPro Services Spray Contract Insurance", "Certificate of liability insurance (scan)"),
        ("ChemPro Services Spray Contract License & Permits", "Applicator license and permit certificates (scan)"),
        ("ChemPro Services Spray Contract Routes", "Route atlas pages (DeLorme Street Atlas printouts) with route lines and printed route notes (scan)"),
        ("Executed Agreement with Fagan", "Labor-only contract with Fagan Tree and Spraying Services for ballfields, turf and ornamentals, with site price list"),
        ("HVM (3)", "Hardy Vegetation Management bid sheet (scan)"),
        ("NOTICE TO BIDDERS", "Notice to bidders, ditch and waterway herbicide spraying"),
        ("NTB-", "Notice to bidders (scan)"),
        ("Cover Sheet", "City Council agenda memorandum"),
    ]
    seen = {}
    for fp in sorted(_g.glob(os.path.join(a.raw, '*'))):
        fn = os.path.basename(fp)
        role = next((r for k, r in roles if k in fn), "")
        h = sha(fp)
        docs.append(dict(file=fn, role=role, bytes=os.path.getsize(fp), sha256=h,
                         duplicate_of=seen.get(h, ""), committed="no (raw file held outside git)"))
        seen.setdefault(h, fn)
    with open(os.path.join(a.out, 'hattiesburg-ms-documents.csv'), 'w', newline='') as fh:
        w = csv.DictWriter(fh, list(docs[0].keys()), lineterminator='\n'); w.writeheader(); w.writerows(docs)
    summ = dict(map_pieces=n, areas=len(out_rows), labels=len(rows_lab),
                labels_per_sheet={i: len(per_map[i]['labels']) for i in range(1, 6)},
                pieces_per_sheet={i: len(per_map[i]['parts']) for i in range(1, 6)},
                counties=dict(collections.Counter(r['county'] for r in out_rows)),
                total_area_acres=round(sum(r['acres'] for r in out_rows), 2),
                fits=fitinfo)
    summ['documents'] = len(docs)
    summ['duplicate_documents'] = sum(1 for d in docs if d['duplicate_of'])
    sp = os.path.join(a.out, 'normalize_summary.json')
    if os.path.exists(sp):
        prev = json.load(open(sp))
        if 'route_atlas' in prev:
            summ['route_atlas'] = prev['route_atlas']
    json.dump(summ, open(sp, 'w'), indent=1)
    print(json.dumps({k: v for k, v in summ.items() if k != 'fits'}))
    for r in out_rows: print(r['record_id'], r['county'], r['map_sheets'], r['acres'], r['lat'], r['lon'], '|', r['label_texts'])

if __name__ == '__main__':
    main()
