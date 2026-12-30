#!/usr/bin/env python3
"""Huron County, Michigan: four scanned contractor application forms, 2026.

The forms were read by eye. The transcription below is the record; the scan itself is not committed.
Applicator names and certification numbers are on the forms and are deliberately not stored.
Writes huron-county-mi-2026-applications.csv, the pending insert SQL and normalize_summary.json.
"""
import csv, hashlib, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
REQUEST = 'mi-huron-county-herbicide'
SOURCE_KEY = 'mi_huron_county_buildings_grounds_contractor_applications_2026'

# page, date, location as written, service checked, target checked, product, active ingredient, EPA reg. no., total applied, unit, time in, time out
FORMS = [
    (1, '2026-04-15', '250 E Huron Ave', 'Applied Crabgrass Control and Fertilizer', '', 'Barricade', 'Prodiamine', '9198-163', '62', 'lbs', '7:19', '9:48'),
    (2, '2026-05-26', '', 'Applied Weed Control and Fertilizer', 'Broadleaf Weeds', 'Escalade 2', '2-4D, Dicamba, Fluroxypyr', '228-442', '10', 'gal', '9:42', '10:10'),
    (3, '2026-05-12', '250 E Huron Ave', 'Applied Weed Control and Fertilizer', 'Broadleaf Weeds', '4 Speed XT', '2-4D, Fluroxypyr, Triclopyr, Dicamba', '228-590', '6', 'gal', '8:01', '8:38'),
    (4, '2026-07-30', '250 E Huron', 'Applied Grub Control', 'Grubs', 'Mineiro 2F', 'Imidacloprid', '91234-137', '6', 'gal', '8:06', '8:30'),
]

FIELDS = ['record_id', 'request_id', 'source_page', 'application_date', 'location_as_written', 'service_checked',
          'target_checked', 'product', 'active_ingredient', 'epa_reg_no', 'total_applied_as_recorded', 'unit_as_recorded',
          'time_in', 'time_out', 'kind', 'location_status', 'confidence', 'note']


def rows():
    out = []
    for (page, date, loc, service, target, product, ai, epa, amt, unit, tin, tout) in FORMS:
        insect = 'Grub' in service
        note = []
        if not loc:
            note.append('Location Applied is blank on this form.')
        if unit == 'gal':
            note.append('The form does not say whether gallons are product or diluted mix.')
        if insect:
            note.append('Insecticide for grubs, not a herbicide.')
        out.append({
            'record_id': f'huron_mi_2026_p{page}',
            'request_id': REQUEST,
            'source_page': page,
            'application_date': date,
            'location_as_written': loc,
            'service_checked': service,
            'target_checked': target,
            'product': product,
            'active_ingredient': ai,
            'epa_reg_no': epa,
            'total_applied_as_recorded': amt,
            'unit_as_recorded': unit,
            'time_in': tin,
            'time_out': tout,
            'kind': 'insecticide application' if insect else 'herbicide application',
            'location_status': 'unmapped',
            'confidence': 'high' if loc else 'medium',
            'note': ' '.join(note),
        })
    return out


def q(v):
    if v is None or v == '':
        return 'NULL'
    return "'" + str(v).replace("'", "''") + "'"


def main():
    data = rows()
    csv_path = os.path.join(HERE, 'huron-county-mi-2026-applications.csv')
    with open(csv_path, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(data)
    sha = hashlib.sha256(open(csv_path, 'rb').read()).hexdigest()

    vals = []
    for r in data:
        props = {k: r[k] for k in FIELDS if k not in ('record_id', 'request_id')}
        props['location'] = 'unmapped; the form gives a street address with no town, or no location'
        vals.append("('MI',%s,%s,%s,'Huron','Huron County',%s,%s,false,NULL,NULL,NULL,%s)" % (
            q(SOURCE_KEY), q(r['record_id']), r['application_date'][:4], q('County buildings and grounds contractor application'),
            q(r['product']), q(json.dumps(props, ensure_ascii=False))))
    n = len(data)
    sql = f"""-- Huron County, Michigan: contractor application forms for county buildings and grounds, 2026.
-- {n} forms, one product each, all unmapped. Prepared for the December 30 daily batch. NOT RUN.
-- Run only at the scheduled batch, with write access. No database writes have been made.
-- Safe to run twice: the source and the rows are inserted only when missing.
-- The source id is assigned by staging.sources_id_seq. Look it up afterwards by source_key.
BEGIN;

INSERT INTO staging.sources (source_key, name, sha256, row_count, notes)
SELECT
  '{SOURCE_KEY}',
  'Huron County, MI contractor application records for county buildings and grounds, 2026',
  '{sha}',
  {n},
  'Four scanned contractor forms dated April 15, May 12, May 26 and July 30, 2026, read by eye. Three herbicide applications and one grub insecticide application. Amounts are the handwritten total applied, in pounds or gallons as written. All four are unmapped. Applicator names and certification numbers are not stored.'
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
    RAISE EXCEPTION 'expected {n} Huron County rows with 0 mapped, found % rows and % mapped', n, m;
  END IF;
END $$;

SELECT id, source_key, row_count FROM staging.sources WHERE source_key = '{SOURCE_KEY}';

COMMIT;
"""
    with open(os.path.join(HERE, 'mi_huron_county_pending_insert.sql'), 'w') as f:
        f.write(sql)
    summary = {
        'rows': n,
        'mapped': 0,
        'herbicide_rows': sum(1 for r in data if r['kind'] == 'herbicide application'),
        'insecticide_rows': sum(1 for r in data if r['kind'] == 'insecticide application'),
        'csv_sha256': sha,
    }
    with open(os.path.join(HERE, 'normalize_summary.json'), 'w') as f:
        json.dump(summary, f, indent=1)
        f.write('\n')
    print(json.dumps(summary))


if __name__ == '__main__':
    main()
