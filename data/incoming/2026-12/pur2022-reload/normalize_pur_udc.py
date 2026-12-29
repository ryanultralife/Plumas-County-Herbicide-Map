#!/usr/bin/env python3
"""Normalize CDPR udc-format PUR files (pur2020.zip - pur2022.zip) for chosen counties.

Same row shape and rules as build/ingest_pur_statewide.py (app_id pur:{year}:{use_no}, one row
per application summing lbs_chm_used and naming the heaviest active ingredient, PLSS-section
centroid, acres only when unit_treated='A'), with two differences that these archives need:

  * product and active-ingredient names come from the archive's product.txt (prodno) and
    chemical.txt (chem_code); the udc files carry only the codes;
  * applic_dt is MM/DD/YYYY in these archives (the build script expects DD-MON-YYYY, which
    is why Placer and Nevada 2022 rows loaded earlier have no date).

Usage: python normalize_pur_udc.py <year> <archive_dir> <out.csv> County [County ...]
  archive_dir = the unzipped archive (holds udc{yy}_{cc}.txt, product.txt, chemical.txt)
"""
import csv, glob, os, sys, time
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'scraper'))
sys.path.insert(0, os.path.join(ROOT, 'build'))
import lib
import pur_pounds
from ingest_pur_statewide import COLS, county_maps, fmt_date, to_f

csv.field_size_limit(200000000)


def date_any(v):
    v = (v or '').strip()
    if len(v) == 10 and v[2] == '/' and v[5] == '/':
        return v
    return fmt_date(v)


def lookup(path, key, val):
    out = {}
    with open(path, encoding='latin-1', newline='') as f:
        for r in csv.DictReader(f):
            out[(r.get(key) or '').strip()] = (r.get(val) or '').strip()
    return out


def main():
    year, base, outpath, want = int(sys.argv[1]), sys.argv[2], sys.argv[3], set(sys.argv[4:])
    find = lambda n: next(iter(glob.glob(os.path.join(base, '**', n), recursive=True)))
    prod = lookup(find('product.txt'), 'prodno', 'product_name')
    chem = lookup(find('chemical.txt'), 'chem_code', 'chemname')
    cmap = county_maps()
    pulled = time.strftime('%Y-%m-%d')
    best, scanned = {}, 0
    for path in sorted(glob.glob(os.path.join(base, '**', 'udc*_*.txt'), recursive=True)):
        with open(path, encoding='latin-1', newline='') as f:
            for row in csv.DictReader(f):
                cc = (row.get('county_cd') or '').strip().zfill(2)
                hit = cmap.get(cc)
                if not hit or hit[0] not in want:
                    continue
                scanned += 1
                county, region = hit
                use_no = (row.get('use_no') or '').strip()
                if not use_no:
                    continue
                prev = best.get(use_no)
                if prev is None:
                    lat, lon, _src = lib.plss_centroid(
                        cc, row.get('base_ln_mer'), row.get('township'), row.get('tship_dir'),
                        row.get('range'), row.get('range_dir'), row.get('section'))
                    acres = to_f(row.get('acre_treated')) if (row.get('unit_treated') or '').strip().upper() == 'A' else None
                    owner = (row.get('grower_id') or '').strip() or None
                    pname = prod.get((row.get('prodno') or '').strip(), '')
                    pname = '' if pname.upper() == 'UNKNOWN' else pname
                    land = lib.classify(owner=owner) or 'ag'
                    rec = [
                        'pur:%d:%s' % (year, use_no), 'pur', region, date_any(row.get('applic_dt')),
                        year, lat, lon, county, land, owner, pname,
                        '', None, 'lbs', lib.applic_method(row.get('aer_gnd_ind')),
                        (row.get('site_code') or '').strip() or None, None, 'completed',
                        'https://calpip.cdpr.ca.gov/', pulled, acres]
                    prev = [pur_pounds.ApplicationPounds(), rec]
                    best[use_no] = prev
                code = (row.get('chem_code') or '').strip()
                prev[0].add(code, chem.get(code, ''), row.get('lbs_chm_used'))
                ai, amount = prev[0].result()
                prev[1][11] = ai
                prev[1][12] = amount
    with open(outpath, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f); w.writerow(COLS)
        for _, r in best.values():
            w.writerow(r[1])
    print('year', year, 'AI-rows', scanned, 'applications', len(best),
          'with lat', sum(1 for _, r in best.values() if r[1][5] is not None),
          'with date', sum(1 for _, r in best.values() if r[1][3]))


if __name__ == '__main__':
    main()
