import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';

const read = (p) => fs.readFileSync(new URL('../' + p, import.meta.url), 'utf8');
const ctx = {};
vm.runInNewContext(read('js/unplaced-note.js'), ctx);
const N = ctx.UnplacedNote;
const summary = JSON.parse(read('data/county_summary.json'));
const states = JSON.parse(read('data/state_unplaced.json'));

test('formats whole-record counts with thousands separators', () => {
  assert.equal(N.fmtInt(0), '0');
  assert.equal(N.fmtInt(49737), '49,737');
  assert.equal(N.fmtInt(52756), '52,756');
});

test('formats pounds with thousands separators and 2 decimals, or says pounds not reported', () => {
  assert.equal(N.fmtLbs(null), 'pounds not reported');
  assert.equal(N.fmtLbs(undefined), 'pounds not reported');
  assert.equal(N.fmtLbs(12.5), '12.50 lb');
  assert.equal(N.fmtLbs(433115.34), '433,115.34 lb');
  assert.equal(N.fmtLbs(495365.09), '495,365.09 lb');
});

test('hides the note when nothing is unplaced', () => {
  assert.equal(N.hideWhenZero(0), true);
  assert.equal(N.hideWhenZero(null), true);
  assert.equal(N.hideWhenZero(3), false);
  assert.equal(N.fromCounty({ rows: 10, mapped: 10, unmapped: 0, held_rows: 0 }, 'Sierra County'), null);
  assert.equal(N.noteHtml(null), '');
  assert.equal(N.fromStateDetail(states.states.AK, { place: 'Alaska' }), null);
});

test('Marin 2020-2025 popover figures match the committed county summary', () => {
  const marin = summary.counties.Marin.unplaced_detail;
  assert.equal(marin.total.rows, 52756);
  assert.equal(marin.total.lbs, 495365.09);
  assert.equal(marin.placed.rows, 3019);
  assert.equal(marin.placed.lbs, 62249.75);
  assert.equal(marin.unplaced.rows, 49737);
  assert.equal(marin.unplaced.lbs, 433115.34);
  assert.equal(marin.unplaced_by_reason.no_location.rows, 49737);
  const byType = Object.fromEntries(marin.unplaced_by_use_type.map((u) => [u.use_type, u]));
  assert.equal(byType.structural_pest_control.rows, 34989);
  assert.equal(byType.structural_pest_control.lbs, 154582.68);
  assert.equal(byType.landscape_maintenance.rows, 12003);
  assert.equal(byType.landscape_maintenance.lbs, 156016.63);
  assert.equal(byType.public_health.rows, 1143);
  assert.equal(byType.public_health.lbs, 7426.27);
  assert.equal(byType.rights_of_way.rows, 818);
  assert.equal(byType.rights_of_way.lbs, 20949.04);

  const info = N.fromCountySummary(summary, { county: 'Marin' });
  assert.equal(info.total.rows, 52756);
  assert.equal(info.placed.rows, 3019);
  assert.equal(info.unplaced.rows, 49737);
  assert.equal(info.unplaced.lbs, 433115.34);
  const html = N.noteHtml(info, { href: '?tab=raw&county=Marin', linkText: 'See this county in Source Data' });
  assert.match(html, /49,737 not on the map/);
  assert.match(html, /52,756 records, 495,365\.09 lb/);
  assert.match(html, /3,019 records, 62,249\.75 lb/);
  assert.match(html, /49,737 records, 433,115\.34 lb/);
  assert.match(html, /Structural pest control: 34,989 records, 154,582\.68 lb/);
  assert.match(html, /Landscape maintenance: 12,003 records, 156,016\.63 lb/);
  assert.match(html, /Public health: 1,143 records, 7,426\.27 lb/);
  assert.match(html, /Rights-of-way: 818 records, 20,949\.04 lb/);
  assert.match(html, /MARIN\/SONOMA MOSQUITO/);
  assert.match(html, /private operators, not named here/);
  assert.match(html, /href="\?tab=raw&amp;county=Marin"/);
  assert.match(html, /aria-haspopup="dialog"/);
});

test('Los Angeles unplaced count matches the committed county summary', () => {
  const la = summary.counties['Los Angeles'];
  const info = N.fromCountySummary(summary, { county: 'Los Angeles' });
  assert.equal(info.unplaced.rows, la.unplaced_detail.unplaced.rows);
  assert.equal(info.unplaced.rows, 663775);
  assert.equal(N.fmtInt(info.unplaced.rows), '663,775');
});

test('statewide California totals come from unplaced_detail_statewide', () => {
  const info = N.fromCountySummary(summary, {});
  assert.equal(info.total.rows, summary.unplaced_detail_statewide.total.rows);
  assert.equal(info.unplaced.rows, summary.unplaced_detail_statewide.unplaced.rows);
  assert.equal(info.held_rows, summary.unplaced_detail_statewide.held_rows);
  assert.equal(summary.db_rows_total, info.total.rows);
});

test('Nevada detail uses the committed state file and hides pounds when they are missing', () => {
  const info = N.fromStateDetail(states.states.NV, { place: 'Nevada' });
  assert.equal(info.unplaced.rows, 74);
  assert.equal(info.unplaced.lbs, 6080.25);
  const html = N.noteHtml(info, { href: '?tab=raw', linkText: 'See the sources' });
  assert.match(html, /74 not on the map/);
  assert.match(html, /Rights-of-way: 43 records, pounds not reported/);
  assert.match(html, /Washoe County \(NV\) Roads Division/);
});
