#!/usr/bin/env python3
"""Newaygo County Road Commission, Michigan: contractor brush control application records, 2020-2026.

Usage: python3 normalize_mi_newaygo_crc.py <folder with the 29 unzipped contractor workbooks>

Each workbook is a weekly herbicide application record. Later workbooks in a week repeat the earlier
days of that week. Deduplication rule: a day entry is one calendar date. Entries for the same date in
different workbooks are the same day when their gallons and location text agree; the filled copy is kept
and the repeats are dropped. A blank copy of a date (printed on the weekly form before that day was
filled in) is not counted as a record. If two filled copies of one date disagreed, both would be kept
and flagged; none did.

Gallons are the total diluted spray mixture, not the amount of herbicide product. The road commission
confirmed this on 2026-12-30 for August 30 and 31, 2020. Every other day uses the same form and the same
'gallons applied' column, so it is read the same way. No gallon or pound totals are computed.
Crew names and certification numbers are not stored.
"""
import csv, datetime, glob, hashlib, json, os, re, sys
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
REQUEST = 'mi-newaygo-county-road-commission-herbicide'
SOURCE_KEY = 'mi_newaygo_crc_brush_control_daily_records_2020_2026'
CONFIRMED_MIX_DAYS = {'2020-08-30', '2020-08-31'}
NOTE = 'gallons of total diluted spray mixture, not product; '
DAYS = ['SUN', 'MON', 'TUES', 'WED', 'THUR', 'FRI', 'SAT']


def s(v):
    if v is None:
        return ''
    if isinstance(v, datetime.datetime):
        return v.date().isoformat()
    if isinstance(v, datetime.time):
        return v.strftime('%H:%M')
    return str(v).strip()


def pdate(v):
    if isinstance(v, datetime.datetime):
        return v.date().isoformat()
    t = s(v)
    m = re.match(r'^(\d\d)/(\d\d)/(\d\d)$', t)
    if m:
        return f'20{m.group(3)}-{m.group(1)}-{m.group(2)}'
    return t if re.match(r'^\d{4}-\d\d-\d\d$', t) else None


def read_workbooks(folder):
    occ, products = [], {}
    files = sorted(glob.glob(os.path.join(folder, '*.xlsx')))
    for f in files:
        wb = openpyxl.load_workbook(f, data_only=True)
        ws = wb['APPLICATION RECORD']
        name = os.path.basename(f)
        plist = []
        for r in range(1, 12):
            a = s(ws.cell(r, 1).value)
            if a and a != 'HERBICIDES' and 'RECORD' not in a:
                epa = s(ws.cell(r, 3).value)
                plist.append(a + (f' ({epa})' if epa and epa != 'N/A' else ''))
        products[name] = plist
        hdr = next(r for r in range(1, 40) if s(ws.cell(r, 1).value).upper() == 'DATE')
        r = hdr + 1
        while r < hdr + 40:
            if s(ws.cell(r, 1).value).upper() in DAYS:
                d = r + 1
                loc = [s(ws.cell(r, 12).value), s(ws.cell(d, 12).value)]
                # 2020-09-06 and 2020-09-07: more location text is written on the line below the date line.
                if pdate(ws.cell(d, 1).value) in ('2020-09-06', '2020-09-07') and s(ws.cell(d + 1, 12).value):
                    loc.append(s(ws.cell(d + 1, 12).value))
                occ.append({
                    'file': name,
                    'date': pdate(ws.cell(d, 1).value),
                    'gallons': s(ws.cell(r, 3).value) or s(ws.cell(d, 3).value),
                    'time': ' - '.join(x for x in [s(ws.cell(r, 4).value), s(ws.cell(d, 4).value)] if x and set(x) != {'-'}),
                    'location': ' | '.join(x for x in loc if x),
                })
                r = d + 1
            else:
                r += 1
    return files, occ, products


def classify(o):
    g, loc = o['gallons'], o['location'].lower()
    if g and g != '0':
        return 'spray day'
    if g == '0' or 'no spray' in loc or 'travel' in loc or 'no work' in loc:
        return 'no spray or no work'
    return 'blank'


def main():
    folder = sys.argv[1]
    files, occ, products = read_workbooks(folder)
    dated = [o for o in occ if o['date']]
    filled = [o for o in dated if classify(o) != 'blank']
    by_date = {}
    for o in filled:
        by_date.setdefault(o['date'], []).append(o)
    kept, repeats, conflicts = [], [], []
    for date in sorted(by_date):
        group = by_date[date]
        variants = {}
        for o in group:
            variants.setdefault((o['gallons'], o['location']), []).append(o)
        if len(variants) > 1:
            conflicts.append(date)
        for key, copies in variants.items():
            kept.append((copies[0], [c['file'] for c in copies]))
            repeats.extend(copies[1:])
    rows, nonapp = [], []
    for o, copies in sorted(kept, key=lambda k: k[0]['date']):
        kind = classify(o)
        rec = {
            'record_id': 'newaygo_' + o['date'].replace('-', ''),
            'request_id': REQUEST,
            'application_date': o['date'],
            'year': o['date'][:4],
            'record_kind': kind,
            'gallons_as_recorded': o['gallons'],
            'gallons_note': '' if kind != 'spray day' else NOTE + (
                'confirmed by the road commission for this day; not summed' if o['date'] in CONFIRMED_MIX_DAYS
                else 'read from the same form the road commission confirmed for 2020-08-30 and 2020-08-31; not summed'),
            'time_as_recorded': o['time'],
            'location_as_written': o['location'],
            'products_listed_on_record': '; '.join(products[o['file']]),
            'location_status': 'unmapped',
            'copies_found': len(copies),
            'source_files': '; '.join(copies),
        }
        (rows if kind == 'spray day' else nonapp).append(rec)
    fields = list(rows[0].keys())
    for fn, data in [('newaygo-crc-brush-control-daily-records.csv', rows),
                     ('newaygo-crc-no-spray-days.csv', nonapp)]:
        with open(os.path.join(HERE, fn), 'w', newline='') as f:
            w = csv.DictWriter(f, fieldnames=fields)
            w.writeheader()
            w.writerows(data)
    rep_fields = ['date', 'file', 'gallons', 'location']
    with open(os.path.join(HERE, 'newaygo-crc-repeated-day-entries.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=rep_fields)
        w.writeheader()
        for o in sorted(repeats, key=lambda o: (o['date'], o['file'])):
            w.writerow({'date': o['date'], 'file': o['file'], 'gallons': o['gallons'], 'location': o['location']})
    csv_path = os.path.join(HERE, 'newaygo-crc-brush-control-daily-records.csv')
    sha = hashlib.sha256(open(csv_path, 'rb').read()).hexdigest()

    def q(v):
        return 'NULL' if v in (None, '') else "'" + str(v).replace("'", "''") + "'"
    vals = []
    for r in rows:
        props = dict(r)
        props['location'] = 'unmapped; the record names townships or the county, or refers to a map that was not released'
        vals.append("('MI',%s,%s,%s,'Newaygo','Newaygo County Road Commission',%s,NULL,false,NULL,NULL,NULL,%s)" % (
            q(SOURCE_KEY), q(r['record_id']), r['year'], q('Roadside brush control spraying, daily record'),
            q(json.dumps(props, ensure_ascii=False))))
    n = len(rows)
    sql = f"""-- Newaygo County Road Commission, Michigan: contractor brush control daily records, 2020-2026.
-- {n} spray days after removing repeated day entries. All unmapped. Prepared for the December 30 daily batch. NOT RUN.
-- Run only at the scheduled batch, with write access. No database writes have been made.
-- Safe to run twice: the source and the rows are inserted only when missing.
-- Gallons are the total diluted spray mixture, not product. No gallon or pound totals are computed.
BEGIN;

INSERT INTO staging.sources (source_key, name, sha256, row_count, notes)
SELECT
  '{SOURCE_KEY}',
  'Newaygo County Road Commission, MI contractor brush control daily records, 2020-2026',
  '{sha}',
  {n},
  'Daily brush control spray records from 29 contractor workbooks for 2020, 2021, 2022, 2023, 2025 and 2026. Later workbooks in a week repeat earlier days; {len(repeats)} repeated day entries were dropped. {len(nonapp)} days recorded as no spray, no work or travel are kept separately and not loaded. Gallons are as recorded on each day and are not summed. All rows are unmapped. Crew names and certification numbers are not stored.'
WHERE NOT EXISTS (
  SELECT 1 FROM staging.sources WHERE source_key = '{SOURCE_KEY}'
);

INSERT INTO staging.state_records (state_abbr, source_key, record_id, year, county, operator, activity, chemical, helicopter, acres, lat, lon, raw_props)
SELECT v.state_abbr, v.source_key, v.record_id, v.year::int, v.county, v.operator, v.activity, v.chemical, v.helicopter::boolean, v.acres::numeric, v.lat::float8, v.lon::float8, v.raw_props::jsonb
FROM (VALUES
""" + ",\n".join(vals) + f"""
) AS v(state_abbr, source_key, record_id, year, county, operator, activity, chemical, helicopter, acres, lat, lon, raw_props)
WHERE NOT EXISTS (
  SELECT 1 FROM staging.state_records s WHERE s.source_key = v.source_key AND s.record_id = v.record_id
)
AND EXISTS (
  SELECT 1 FROM staging.sources src WHERE src.source_key = v.source_key
);
-- Expect {n} rows inserted on the first run and 0 on a rerun.

DO $$
DECLARE n int; m int;
BEGIN
  SELECT count(*), count(lat) INTO n, m
  FROM staging.state_records
  WHERE source_key = '{SOURCE_KEY}';
  IF n <> {n} OR m <> 0 THEN
    RAISE EXCEPTION 'expected {n} Newaygo rows with 0 mapped, found % rows and % mapped', n, m;
  END IF;
END $$;

SELECT id, source_key, row_count FROM staging.sources WHERE source_key = '{SOURCE_KEY}';

COMMIT;
"""
    with open(os.path.join(HERE, 'mi_newaygo_crc_pending_insert.sql'), 'w') as f:
        f.write(sql)
    years = {}
    for r in rows:
        years[r['year']] = years.get(r['year'], 0) + 1
    summary = {
        'workbooks': len(files),
        'dated_day_slots': len(dated),
        'filled_day_entries': len(filled),
        'distinct_filled_days': len(by_date),
        'repeated_day_entries_dropped': len(repeats),
        'dates_with_conflicting_copies': conflicts,
        'spray_day_rows': n,
        'spray_day_rows_by_year': years,
        'no_spray_or_no_work_days': len(nonapp),
        'mapped': 0,
        'csv_sha256': sha,
    }
    with open(os.path.join(HERE, 'normalize_summary.json'), 'w') as f:
        json.dump(summary, f, indent=1)
        f.write('\n')
    print(json.dumps(summary, indent=1))


if __name__ == '__main__':
    main()
