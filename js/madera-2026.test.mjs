import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';

const read = p => fs.readFileSync(new URL(p, import.meta.url), 'utf8');
const context = { window: {}, SCOPE: { county: 'Madera', place: null } };
context.window = context;
vm.createContext(context);
vm.runInContext(read('./madera-2026.js'), context);
const Madera2026 = context.Madera2026;
const data = JSON.parse(read('../data/madera-2026.json'));
const uploaded = JSON.parse(fs.readFileSync(new URL('../data/madera-2026.json', import.meta.url), 'utf8'));
const html = read('../index.html');
const counting = read('../docs/counting-rules.md');
const workflow = read('../.github/workflows/application-counts.yml');
const ingest = JSON.parse(read('../data/ingest_log.json'));
const countySummary = JSON.parse(read('../data/county_summary.json'));

test('published JSON keeps the uploaded figures and names all pesticides', () => {
  assert.equal(data.county, 'Madera');
  assert.equal(data.year, 2026);
  assert.match(data.title, /all pesticides/i);
  assert.equal(data.totals.rows, 100431);
  assert.equal(data.totals.lbs_ai, 6574599.22);
  assert.equal(data.totals.date_start, '2026-01-01');
  assert.equal(data.totals.date_end, '2026-12-28');
  assert.equal(data.totals.rows_without_amount, 25316);
  assert.equal(data.by_month.length, 12);
  assert.equal(data.top_ingredients.at(-1).other, true);
  assert.equal(data.top_crops.at(-1).other, true);
  assert.equal(uploaded.totals.lbs_ai, 6574599.22);
});

test('card shows all-pesticide wording, both caveats, crops and sites, and whole pounds', () => {
  const card = Madera2026.html(data);
  assert.match(card, /id="madera2026Card"/);
  assert.match(card, /all pesticides/i);
  assert.match(card, /not only herbicides|including herbicides, insecticides, fungicides/);
  assert.match(card, /The most recent months may be incomplete/);
  assert.match(card, /not directly comparable with the earlier years shown on the map/);
  assert.match(card, /Crops and sites/);
  assert.match(card, /100,431/);
  assert.match(card, /6,574,599 lb/);
  assert.match(card, /25,316/);
  assert.match(card, /reported use rows/i);
  assert.doesNotMatch(card, /applications on the map/i);
  assert.doesNotMatch(card, /Pounds are rounded to two decimals/);
  assert.doesNotMatch(card, /year-over-year|compared with 2025|% change/i);
  const cropHeading = card.indexOf('Crops and sites');
  const otherCrops = card.indexOf('Other crops and sites');
  const almonds = card.indexOf('Almonds');
  assert.ok(cropHeading >= 0 && almonds > cropHeading && otherCrops > almonds);
  const otherIng = card.indexOf('Other ingredients');
  const sulfur = card.indexOf('Sulfur');
  assert.ok(sulfur >= 0 && otherIng > sulfur);
  assert.match(card, /738,254/);
  assert.equal(Madera2026.wholeLbs(738253.5), '738,254');
});

test('escapes JSON text and keeps Other last even if the list is shuffled', () => {
  const dirty = {
    ...data,
    title: 'Madera <script>alert(1)</script>',
    source: 'County "Ag" & Commissioner',
    top_crops: [
      { name: 'Other crops and sites', other: true, lbs_ai: 1, share_pct: 1 },
      { name: 'Almonds', lbs_ai: 2, share_pct: 2 }
    ]
  };
  const card = Madera2026.html(dirty);
  assert.match(card, /Madera &lt;script&gt;alert\(1\)&lt;\/script&gt;/);
  assert.match(card, /County &quot;Ag&quot; &amp; Commissioner/);
  assert.doesNotMatch(card, /<script>alert\(1\)<\/script>/);
  assert.ok(card.indexOf('Almonds') < card.indexOf('Other crops and sites'));
});

test('shows only for Madera with no place selected', () => {
  context.SCOPE = { county: 'Madera', place: null };
  assert.equal(Madera2026.shouldShow(), true);
  context.SCOPE = { county: 'Madera', place: 'madera' };
  assert.equal(Madera2026.shouldShow(), false);
  context.SCOPE = { county: 'Fresno', place: null };
  assert.equal(Madera2026.shouldShow(), false);
  context.SCOPE = { county: null, place: null };
  assert.equal(Madera2026.shouldShow(), false);
});

test('homepage hooks stay small and the summary stays out of map totals', () => {
  assert.match(html, /js\/madera-2026\.js/);
  assert.match(html, /madera2026Slot/);
  assert.match(html, /Madera2026\.mount/);
  assert.match(html, /Madera2026\.syncLink/);
  assert.match(html, /Madera2026\.load/);
  assert.match(html, /Madera2026\.afterRender/);
  assert.match(counting, /temporary Madera County 2026 pesticide-use summary is outside map totals/i);
  assert.match(workflow, /js\/madera-2026\.test\.mjs/);
  const loads = ingest.loads || ingest;
  const blob = JSON.stringify(loads);
  assert.doesNotMatch(blob, /madera-2026|6574599\.22/);
  assert.doesNotMatch(JSON.stringify(countySummary.counties.Madera), /madera-2026/);
  const maderaAg = (countySummary.counties.Madera.sources || []).find((s) => s.id === 'cpra-madera-ag');
  assert.ok(maderaAg, 'loaded Madera 2026 county rows stay in the county summary');
  assert.equal(maderaAg.rows, 100431);
});
