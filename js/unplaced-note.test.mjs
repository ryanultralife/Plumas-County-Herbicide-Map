import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';

const read = (p) => fs.readFileSync(new URL('../' + p, import.meta.url), 'utf8');
const ctx = {};
vm.runInNewContext(read('js/unplaced-note.js'), ctx);
const N = ctx.UnplacedNote;
const summary = JSON.parse(read('data/county_summary.json'));

test('formats whole-record counts with thousands separators', () => {
  assert.equal(N.fmtInt(0), '0');
  assert.equal(N.fmtInt(49), '49');
  assert.equal(N.fmtInt(49737), '49,737');
  assert.equal(N.fmtInt(4345984), '4,345,984');
});

test('formats pounds only from a real number', () => {
  assert.equal(N.fmtLbs(null), '');
  assert.equal(N.fmtLbs(undefined), '');
  assert.equal(N.fmtLbs(12.5), '12.5 lb');
  assert.equal(N.fmtLbs(1483.93), '1,484 lb');
});

test('hides the note when nothing is unplaced', () => {
  assert.equal(N.hideWhenZero(0), true);
  assert.equal(N.hideWhenZero(null), true);
  assert.equal(N.hideWhenZero(3), false);
  assert.equal(N.fromCounty({ rows: 10, mapped: 10, unmapped: 0, held_rows: 0 }, 'Sierra County'), null);
  assert.equal(N.noteHtml(null), '');
  assert.equal(N.leadText({ unplaced: 0, place: 'Marin County' }), '');
  assert.equal(N.fromStateDoc({ sources: [{ rows: 5, mapped: 5, kind: 'treated' }] }, { place: 'Alaska' }), null);
});

test('Marin unplaced count is rows minus mapped from the shipped county summary', () => {
  const marin = summary.counties.Marin;
  assert.equal(marin.rows - marin.mapped, 49737);
  const info = N.fromCountySummary(summary, { county: 'Marin' });
  assert.equal(info.unplaced, 49737);
  assert.equal(info.lbs, null);
  assert.match(N.leadText(info), /49,737 more records in Marin County aren't on the map\./);
  assert.doesNotMatch(N.leadText(info), / lb/);
  const html = N.noteHtml(info, { href: '?tab=raw&county=Marin', linkText: 'See this county in Source Data' });
  assert.match(html, /49,737 more records/);
  assert.match(html, /href="\?tab=raw&amp;county=Marin"/);
  assert.match(html, /no field location/);
});

test('Los Angeles unplaced count matches the shipped county summary', () => {
  const la = summary.counties['Los Angeles'];
  const info = N.fromCountySummary(summary, { county: 'Los Angeles' });
  assert.equal(info.unplaced, la.rows - la.mapped + (la.held_rows || 0));
  assert.equal(info.unplaced, 663727);
  assert.match(N.fmtInt(info.unplaced), /663,727/);
});

test('statewide California totals add the county rows and keep pounds off until unmapped pounds exist', () => {
  let rows = 0, mapped = 0, held = 0;
  Object.values(summary.counties).forEach((c) => {
    rows += c.rows;
    mapped += c.mapped;
    held += c.held_rows || 0;
  });
  const info = N.fromCountySummary(summary, {});
  assert.equal(info.rows, rows);
  assert.equal(info.mapped, mapped);
  assert.equal(info.unplaced, rows - mapped + held);
  assert.equal(info.lbs, null);
  assert.equal(summary.db_rows_total, rows);
});

test('held rows count as unplaced and show in the reason list', () => {
  const info = N.fromCounty({
    rows: 10, mapped: 8, unmapped: 2, held_rows: 3,
    sources: [{ id: 'pur', mapped: 8, unmapped: 2 }]
  }, 'Butte County');
  assert.equal(info.unplaced, 5);
  assert.equal(info.reasons.held, 3);
  assert.equal(info.reasons.no_location, 2);
  assert.match(N.reasonLines(info).join(' '), /3 are held/);
});

test('shows pounds only when unmapped pounds are stored', () => {
  const withLbs = N.fromCounty({
    rows: 4, mapped: 1, unmapped: 3, unmapped_lbs: 12.5,
    sources: [{ id: 'pur', mapped: 1, unmapped: 3 }]
  }, 'Marin County');
  assert.equal(withLbs.lbs, 12.5);
  assert.match(N.leadText(withLbs), /12\.5 lb/);
  const fromAmounts = N.fromCounty({
    rows: 4, mapped: 1, unmapped: 3,
    unmapped_amounts: [{ unit: 'lbs', amount: 9, rows: 3 }],
    sources: [{ id: 'cpra-butte-pw', mapped: 0, unmapped: 3 }]
  }, 'Butte County');
  assert.equal(fromAmounts.lbs, 9);
});

test('state documents hide the note at zero and break down missing locations', () => {
  const info = N.fromStateDoc({
    sources: [
      { rows: 10, mapped: 10, kind: 'treated' },
      { rows: 4, mapped: 0, kind: 'summary' },
      { rows: 8, mapped: 5, kind: 'treated' }
    ]
  }, { place: 'Nevada' });
  assert.equal(info.unplaced, 7);
  assert.equal(info.reasons.no_location, 4);
  assert.equal(info.reasons.unmatched, 3);
  assert.equal(info.lbs, null);
  assert.match(N.noteHtml(info), /7 more records in Nevada/);
});

test('column rules send monthly and PUR rows with no point to no location', () => {
  assert.equal(N.reasonFromColumns({ mapped: true, source: 'pur' }), 'mapped');
  assert.equal(N.reasonFromColumns({ mapped: false, source: 'pur' }), 'no_location');
  assert.equal(N.reasonFromColumns({ mapped: false, loc_quality: 'unmapped-countywide', source: 'cpra-x' }), 'no_location');
  assert.equal(N.reasonFromColumns({ mapped: false, land_type: 'roadside', source: 'facts' }), 'no_location');
  assert.equal(N.reasonFromColumns({ mapped: false, land_type: 'ag', source: 'facts' }), 'unmatched');
});
