#!/usr/bin/env python3
"""Santa Clara County Agricultural Commissioner: operator-ID and restricted-material permit sites,
permit conditions, notices of intent, and a derived field-boundary layer.

Inputs (CalAgPermits exports, the two 'Redacted' workbooks still carry agent and permittee contact columns):
  PermitSearchResults_Redacted.xlsx            sheet PermitSiteCommSearchResults  (one row per permit, site and commodity)
  PermitConditionsSearchResults_Redacted.xlsx  sheet PermitConditionsSearchResults (one row per permit and condition code)
  NoticeOfIntent.xlsx                          sheet NoticeOfIntent
  field_boundaries_43.shp / .dbf / .prj        county field polygons (NAD83 California Teale Albers)

Personal contact and individual-identifier columns are dropped before anything is written (see CONTACT
in calagpermits_common.py: agent names, mailing and physical addresses, phones, faxes, emails, issuing
officer, applicator, submitted/entered/reviewed-by, and the free-text site columns that hold street
addresses). No 'Search Criteria' sheet is read: those sheets name the county user who ran the export.
Stray emails, phones and street addresses in kept columns are blanked. Operator (permittee) names are
kept, as in normalize_slo.py, except the withheld ones below.

Beehive locations are confidential under Food and Agricultural Code section 29041: the section
(M/T/R/S) columns are blanked on beehive commodity rows, and beehive polygons are left out of the
field layer. Everything else is kept as delivered.

Field layer: the polygons carry permit number, site id and permit year, so they key to the permit-site
file. The permittee name, site name and location narrative are not written (the narrative holds street
addresses); coordinates are reprojected to WGS84 and rounded to 5 decimals (about 1 m).

The raw files are git-ignored and stay off-repo; this script is the reproducible record.

Usage (from the repo root; the field layer needs pyproj):
    python data/incoming/2026-12/normalize_santa_clara.py <raw folder> [--dpr <CDPR PUR extract csv>]
"""
import os, sys, csv, io, json, struct, collections
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import calagpermits_common as cc
from calagpermits_common import cli

# Permittee name withheld (blanked in every file, left out of the roster):
#   430870  an LLC named after a street address and parcel number
#   4300521 the county's test account, not a real permittee
WITHHOLD = {'430870', '4300521'}

JOBS = [
    dict(src='PermitSearchResults_Redacted.xlsx', sheet='PermitSiteCommSearchResults', kind='sites', out='santa-clara-permit-sites.csv'),
    dict(src='PermitConditionsSearchResults_Redacted.xlsx', sheet='PermitConditionsSearchResults', kind='conditions', out='santa-clara-permit-conditions.csv'),
    dict(src='NoticeOfIntent.xlsx', sheet='NoticeOfIntent', kind='noi', out='santa-clara-notice-of-intent.csv'),
]
OUT = os.path.join(HERE, 'santa-clara')
ROSTER = os.path.join(HERE, 'santa-clara-2022-2027.csv')
LOC_COLS = ('M', 'T', 'R', 'S', 'Meridian', 'Township', 'Range', 'Section')


def fold_roster_case(path):
    """Permit suffix letters appear in both cases (the NOI export writes them in lower case).
    The enrich step joins on the upper-cased id, so ids are upper-cased and duplicates folded
    (first row kept: the permit export's row sorts before the NOI row). Returns ids folded."""
    with io.open(path, encoding='utf-8', newline='') as f:
        rd = csv.reader(f); hdr = next(rd); rows = list(rd)
    seen, out, folded = set(), [], []
    for r in rows:
        r[0] = r[0].upper()
        if r[0] in seen:
            folded.append(r[0]); continue
        seen.add(r[0]); out.append(r)
    with io.open(path, 'w', encoding='utf-8', newline='\n') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(hdr); w.writerows(out)
    return folded


def blank_beehive_locations(path):
    """Blank the section columns on beehive rows (FAC 29041). Returns rows changed."""
    with io.open(path, encoding='utf-8', newline='') as f:
        rd = csv.reader(f); hdr = next(rd); rows = list(rd)
    if 'Commodity' not in hdr:
        return 0
    ci = hdr.index('Commodity'); li = [hdr.index(c) for c in LOC_COLS if c in hdr]
    n = 0
    for r in rows:
        if 'BEEHIVE' in r[ci].upper() and any(r[i] for i in li):
            for i in li:
                r[i] = ''
            n += 1
    with io.open(path, 'w', encoding='utf-8', newline='\n') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(hdr); w.writerows(rows)
    return n


# ---------- field boundaries: minimal shapefile reader (no pyshp dependency) ----------
def read_shp(path):
    b = open(path, 'rb').read()
    assert struct.unpack('>i', b[:4])[0] == 9994 and struct.unpack('<i', b[32:36])[0] == 5, 'expected a polygon shapefile'
    recs, pos = [], 100
    while pos < len(b):
        _, cl = struct.unpack('>ii', b[pos:pos + 8]); body = b[pos + 8:pos + 8 + cl * 2]; pos += 8 + cl * 2
        t, = struct.unpack('<i', body[:4])
        if t == 0:
            recs.append([]); continue
        np_, npt = struct.unpack('<ii', body[36:44])
        parts = struct.unpack('<%di' % np_, body[44:44 + 4 * np_]); o = 44 + 4 * np_
        xy = struct.unpack('<%dd' % (2 * npt), body[o:o + 16 * npt])
        pts = [(xy[2 * i], xy[2 * i + 1]) for i in range(npt)]
        recs.append([pts[parts[i]:(parts[i + 1] if i + 1 < np_ else npt)] for i in range(np_)])
    return recs


def read_dbf(path):
    d = open(path, 'rb').read()
    nrec, hl, rl = struct.unpack('<IHH', d[4:12]); fields, o = [], 32
    while d[o] != 0x0D:
        fields.append((d[o:o + 11].split(b'\0')[0].decode(), d[o + 16])); o += 32
    rows = []
    for i in range(nrec):
        r = d[hl + i * rl:hl + (i + 1) * rl]; p = 1; row = {}
        for nm, ln in fields:
            row[nm] = r[p:p + ln].decode('latin-1').strip(); p += ln
        rows.append(row)
    return rows


def signed_area(r):
    return sum(r[i][0] * r[i + 1][1] - r[i + 1][0] * r[i][1] for i in range(len(r) - 1)) / 2


def iso(v):
    """The dbf holds dates as YYYYMMDD; the companion csv holds M/D/YYYY."""
    v = (v or '').strip()
    if len(v) == 8 and v.isdigit():
        return f"{v[:4]}-{v[4:6]}-{v[6:]}"
    d = v.split(' ')[0].split('/')
    return f"{d[2]}-{int(d[0]):02d}-{int(d[1]):02d}" if len(d) == 3 and all(x.isdigit() for x in d) else ''


def field_layer(raw, out_path, withhold):
    from pyproj import Transformer
    prj = open(os.path.join(raw, 'field_boundaries_43.prj')).read()
    tr = Transformer.from_crs(prj, 4326, always_xy=True)
    recs = read_shp(os.path.join(raw, 'field_boundaries_43.shp')); rows = read_dbf(os.path.join(raw, 'field_boundaries_43.dbf'))
    assert len(recs) == len(rows)
    feats, excl = [], collections.Counter()
    for rings, a in zip(recs, rows):
        if a['permit_num'].upper() in withhold:
            excl['withheld or test permit'] += 1; continue
        if 'BEEHIVE' in a['crop_list'].upper():
            excl['beehive site (FAC 29041)'] += 1; continue
        # shapefile rings: clockwise = exterior, counter-clockwise = hole
        polys = []
        for r in rings:
            ring = [[round(x, 5), round(y, 5)] for x, y in zip(*tr.transform([p[0] for p in r], [p[1] for p in r]))]
            if signed_area(r) < 0:
                polys.append([ring])
            elif polys:
                polys[-1].append(ring)
        try:
            size = float(a['size'])
        except ValueError:
            size = None   # the county wrote overflow asterisks for a few sites
        props = collections.OrderedDict([
            ('permit_num', a['permit_num']), ('site_id', a['site_id']), ('permit_year', int(a['permit_yr'])),
            ('version', int(a['Version'])), ('status', a['status']),
            ('most_recent_for_year', a['MostRecYr'] == '1'), ('most_recent_overall', a['MostRecAll'] == '1'),
            ('effective', iso(a['p_eff_date'])), ('expires', iso(a['p_exp_date'])),
            ('crop_list', a['crop_list']), ('size', size), ('size_units', a['size_units']),
            ('calc_acres', round(float(a['calc_acres']), 3)), ('mtrs', a['mtrs'])])
        feats.append({'type': 'Feature', 'properties': props, 'geometry': {'type': 'MultiPolygon', 'coordinates': polys}})
    with io.open(out_path, 'w', encoding='utf-8', newline='\n') as f:
        json.dump({'type': 'FeatureCollection', 'features': feats}, f, separators=(',', ':'))
        f.write('\n')
    return {'records_in': len(rows), 'features_out': len(feats), 'excluded': dict(excl),
            'permits': len({x['properties']['permit_num'] for x in feats}),
            'by_permit_year': dict(sorted(collections.Counter(str(x['properties']['permit_year']) for x in feats).items()))}


if __name__ == "__main__":
    cli('Santa Clara', '43', JOBS, OUT, ROSTER, WITHHOLD)
    raw = sys.argv[1]
    sp = os.path.join(OUT, 'normalize_summary.json'); summ = json.load(open(sp))
    for job in JOBS:
        n = blank_beehive_locations(os.path.join(OUT, job['out']))
        summ['files'][job['out']]['beehive_rows_location_blanked'] = n
        print(job['out'], 'beehive rows with section blanked:', n)
    if os.path.exists(os.path.join(raw, 'field_boundaries_43.shp')):
        summ['field_layer'] = {'file': 'santa-clara-field-boundaries.geojson',
                               **field_layer(raw, os.path.join(OUT, 'santa-clara-field-boundaries.geojson'), {w.upper() for w in WITHHOLD})}
        print('field layer', summ['field_layer'])
    folded = fold_roster_case(ROSTER)
    summ['roster']['permits'] -= len(folded); summ['roster']['ids_folded_by_case'] = folded
    summ['roster']['by_issuing_county_prefix'] = dict(collections.Counter(r.split(',')[0][:2] for r in open(ROSTER).read().splitlines()[1:]).most_common())
    print('roster permits', summ['roster']['permits'], 'folded', len(folded))
    json.dump(summ, open(sp, 'w'), indent=1)
