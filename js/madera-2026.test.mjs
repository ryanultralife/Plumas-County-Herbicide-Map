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

test('Madera county summary counts the loaded 2026 county rows once and adds no card or pending rows', () => {
  const county = countySummary.counties.Madera;
  const sum = (items, f) => items.reduce((n, item) => n + f(item), 0);
  const lbs = (s) => sum((s.amounts || []).filter((a) => a.unit === 'lbs'), (a) => a.amount);
  const cents = (n) => Math.round(n * 100);

  // Loaded public.applications rows, source cpra-madera-ag: 100,431 rows, 6,574,599.219142 lb.
  assert.deepEqual(county.sources.map((s) => s.id).sort(), ['cpra-madera-ag', 'facts', 'pur']);
  const madera = county.sources.find((s) => s.id === 'cpra-madera-ag');
  const pur = county.sources.find((s) => s.id === 'pur');
  const facts = county.sources.find((s) => s.id === 'facts');
  assert.equal(madera.status, 'loaded');
  assert.equal(madera.rows, 100431);
  assert.equal(madera.mapped, 92274);
  assert.equal(madera.unmapped, 8157);
  assert.equal(madera.y0, 2026);
  assert.equal(madera.y1, 2026);
  assert.deepEqual(madera.amounts, [{ unit: 'lbs', amount: 6574599.22, rows: 100431 }]);
  assert.deepEqual(madera.unmapped_amounts, [{ unit: 'lbs', amount: 223273.18, rows: 8157 }]);

  // Statewide PUR for Madera covers 2020-2025 only.
  assert.equal(pur.rows, 607400);
  assert.equal(pur.y0, 2020);
  assert.equal(pur.y1, 2025);
  assert.equal(lbs(pur), 47567319.48);
  assert.equal(facts.rows, 163);
  assert.equal(lbs(facts), 0);

  // County totals are the three loaded sources once each. The temporary card describes
  // the same 2026 rows and is not added again.
  assert.equal(county.rows, 707994);
  assert.equal(county.rows, 607400 + 100431 + 163);
  assert.equal(county.mapped, 653304);
  assert.equal(county.unmapped, 54690);
  for (const k of ['rows', 'mapped', 'unmapped']) {
    assert.equal(county[k], sum(county.sources, (s) => s[k]), k);
  }
  assert.equal(county.rows - (pur.rows + facts.rows), madera.rows);
  assert.notEqual(county.rows, sum(county.sources, (s) => s.rows) + data.totals.rows);

  // The 833 late-filed 2022-2025 rows remain outside the loaded data and the county summary.
  assert.equal(county.held_rows, 0);
  assert.deepEqual(county.held, []);
  assert.doesNotMatch(JSON.stringify(county), /madera-2026|cpra-madera-ag-late-filed|county-2026-summary/);

  const detail = county.unplaced_detail;
  assert.deepEqual(detail.sources.map((s) => s.id).sort(), ['cpra-madera-ag', 'facts', 'pur']);
  const dm = detail.sources.find((s) => s.id === 'cpra-madera-ag');
  assert.equal(dm.total.rows, 100431);
  assert.equal(dm.total.lbs, 6574599.22);
  assert.equal(dm.total.lbs_known_rows, 75115);
  assert.equal(dm.total.lbs_unknown_rows, 25316);
  assert.equal(dm.placed.rows, 92274);
  assert.equal(dm.placed.lbs, 6351326.04);
  assert.equal(dm.unplaced.rows, 8157);
  assert.equal(dm.unplaced.lbs, 223273.18);
  assert.equal(detail.total.rows, 707994);
  assert.equal(cents(detail.total.lbs), cents(47567319.48) + cents(6574599.22));
  assert.equal(cents(detail.total.lbs), sum(detail.sources, (s) => cents(s.total.lbs || 0)));
  assert.equal(cents(detail.placed.lbs) + cents(detail.unplaced.lbs), cents(detail.total.lbs));
  assert.equal(cents(county.unmapped_lbs), cents(2000242.02) + cents(223273.18));

  for (const [name, c] of Object.entries(countySummary.counties)) {
    const ids = c.sources.map((s) => s.id);
    assert.equal(ids.filter((id) => id === 'cpra-madera-ag').length, name === 'Madera' ? 1 : 0, name);
    assert.equal(ids.includes('cpra-madera-ag-late-filed'), false, name);
  }
  assert.equal(countySummary.db_rows_total, sum(Object.values(countySummary.counties), (c) => c.rows));

  const generator = read('../build/gen_county_summary.py');
  assert.doesNotMatch(generator, /madera-2026|county-2026-summary|pending_applications|late-filed/);
});
