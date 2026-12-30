import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';

const read = p => fs.readFileSync(new URL(p, import.meta.url), 'utf8');
const context = { window: {}, SCOPE: { county: 'Madera', place: null } };
context.window = context;
vm.createContext(context);
vm.runInContext(read('./county-2026-summary.js'), context);
vm.runInContext(read('./madera-2026.js'), context);
const Madera2026 = context.Madera2026;
const data = JSON.parse(read('../data/madera-2026.json'));
const html = read('../index.html');
const counting = read('../docs/counting-rules.md');
const workflow = read('../.github/workflows/application-counts.yml');
const ingest = JSON.parse(read('../data/ingest_log.json'));
const countySummary = JSON.parse(read('../data/county_summary.json'));

function cents(n) {
  return Math.round(+n * 100);
}

test('published JSON keeps the accepted individual-use figures and names all pesticides', () => {
  assert.equal(data.county, 'Madera');
  assert.equal(data.year, 2026);
  assert.match(data.title, /all pesticides/i);
  assert.equal(data.totals.rows, 89599);
  assert.equal(data.totals.lbs_ai, 6181058.77);
  assert.equal(data.totals.date_start, '2026-01-01');
  assert.equal(data.totals.date_end, '2026-12-10');
  assert.equal(data.totals.rows_without_amount, 24301);
  assert.equal(data.totals.rows_without_amount_by_reason.withheld_implausible_quantity, 2);
  assert.equal(data.by_month.length, 12);
  assert.equal(data.top_ingredients.at(-1).other, true);
  assert.equal(data.top_crops.at(-1).other, true);
  assert.equal(data.not_fully_accepted.combined.rows, 2280);
  assert.equal(data.not_fully_accepted.combined.lbs_ai, 160526.92);
  assert.equal(data.rejected['REJ/DPR'].rows, 395);
  assert.equal(data.rejected['REJ/DPR'].lbs_ai, 9740.35);
  assert.equal(data.monthly_summaries.accepted.rows, 8084);
  assert.equal(data.monthly_summaries.accepted.lbs_ai, 217644.48);
  assert.equal(data.monthly_summaries.accepted.rows_without_amount, 194);
  assert.equal(data.monthly_summaries.accepted.applications_reported, undefined);
  assert.equal(data.monthly_summaries.accepted.top_products, undefined);
  assert.equal(data.monthly_summaries.not_counted.combined.rows, 73);
  assert.equal(data.monthly_summaries.not_counted.combined.lbs_ai, 5628.7);
});

test('month rows and pounds add up to the headline', () => {
  const rows = data.by_month.reduce((sum, row) => sum + row.rows, 0);
  const pounds = data.by_month.reduce((sum, row) => sum + cents(row.lbs_ai), 0);
  assert.equal(rows, 89599);
  assert.equal(pounds, cents(6181058.77));
  assert.equal(data.totals.rows, 89599);
  assert.equal(cents(data.totals.lbs_ai), cents(6181058.77));
});

test('monthly section adds up to 8,084 rows and 217,644.48 lb', () => {
  const months = data.monthly_summaries.accepted.by_month;
  assert.equal(months.reduce((sum, row) => sum + row.rows, 0), 8084);
  assert.equal(months.reduce((sum, row) => sum + cents(row.lbs_ai), 0), cents(217644.48));
  assert.equal(months.reduce((sum, row) => sum + row.rows_without_amount, 0), 194);
});

test('the earlier-total steps add up exactly', () => {
  assert.equal(100431 - 2318 - 430 - 8084, 89599);
  assert.equal(
    cents(6574599.22) - cents(160552.92) - cents(15343.05) - cents(217644.48),
    cents(6181058.77)
  );
  assert.equal(38 + 35, 73);
  assert.equal(cents(26) + cents(5602.7), cents(5628.7));
  assert.equal(2280 + 38, 2318);
  assert.equal(395 + 35, 430);
});

test('card counts accepted individual uses and keeps other rows outside the total', () => {
  const card = Madera2026.html(data);
  assert.match(card, /id="madera2026Card"/);
  assert.match(card, /all pesticides, not only herbicides/i);
  assert.match(card, /not on the map yet/);
  assert.match(card, /The most recent months may be incomplete/);
  assert.match(card, /corrected method/);
  assert.match(card, /aren't directly comparable with earlier years on the map|are not directly comparable with earlier years on the map/);
  assert.match(card, /89,599/);
  assert.match(card, /6,181,058\.77 lb/);
  assert.match(card, /24,301/);
  assert.match(card, /Accepted use report rows/);
  assert.match(card, /Rows with no pounds shown/);
  assert.match(card, /have no pounds shown/);
  assert.match(card, /Crops and sites/);
  assert.match(card, /Not counted: 2,280 individual-use rows not fully accepted \(160,526\.92 lb\)/);
  assert.match(card, /Not counted: 395 individual-use rows from rejected reports with no accepted replacement \(9,740\.35 lb\)/);
  assert.match(card, /The total shown earlier on this card, 100,431 rows and 6,574,599\.22 lb, included the reports that were not accepted and the monthly summaries/);
  assert.match(card, /2 accepted rows are left out of the pounds because they are far above the usual rate/);
  assert.equal((card.match(/far above the usual rate/g) || []).length, 1);
  assert.doesNotMatch(card, /Monthly summary reports are part of this total/);
  assert.doesNotMatch(card, /OK\/SUB|OK\/DPR|REJ\/DPR|ACC\/DPR/);
  assert.doesNotMatch(card, /97,683|6,398,703/);
  assert.doesNotMatch(card, /Rows with no amount/);
  assert.doesNotMatch(card, /applications on the map/i);
  const cropHeading = card.indexOf('Crops and sites');
  const otherCrops = card.indexOf('Other crops and sites');
  const almonds = card.indexOf('Almonds');
  assert.ok(cropHeading >= 0 && almonds > cropHeading && otherCrops > almonds);
  const otherIng = card.indexOf('Other ingredients');
  const sulfur = card.indexOf('Sulfur');
  assert.ok(sulfur >= 0 && otherIng > sulfur);
});

test('monthly summaries stay in a separate section and hide missing fields', () => {
  const card = Madera2026.html(data);
  const monthlyAt = card.indexOf('id="madera2026MonthlyCard"');
  const applicationAt = card.indexOf('id="madera2026Card"');
  assert.ok(applicationAt >= 0 && monthlyAt > applicationAt);
  assert.match(card, /never added to the application total above/);
  assert.match(card, /Accepted monthly summary reports only/);
  assert.match(card, /January through December 2026/);
  assert.match(card, /8,084/);
  assert.match(card, /217,644\.48 lb/);
  assert.match(card, /194 accepted monthly summary rows have no pounds shown/);
  assert.match(card, /73 more monthly summary rows were not accepted \(5,628\.70 lb\) and are not counted/);
  const monthly = card.slice(monthlyAt);
  assert.doesNotMatch(monthly, /Applications reported/);
  assert.doesNotMatch(monthly, /Top products in accepted monthly summaries/);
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
  assert.match(html, /js\/county-2026-summary\.js/);
  assert.match(html, /js\/madera-2026\.js/);
  assert.match(html, /madera2026Slot/);
  assert.match(html, /Madera2026\.mount/);
  assert.match(html, /Madera2026\.syncLink/);
  assert.match(html, /Madera2026\.load/);
  assert.match(html, /Madera2026\.afterRender/);
  assert.match(counting, /temporary Madera County 2026 pesticide-use summary is outside map totals/i);
  assert.match(counting, /accepted, individually reported uses/);
  assert.match(counting, /Accepted monthly summaries are shown separately/);
  assert.match(workflow, /js\/madera-2026\.test\.mjs/);
  const loads = ingest.loads || ingest;
  const blob = JSON.stringify(loads);
  assert.doesNotMatch(blob, /madera-2026|6181058\.77|6398703\.25|6574599\.22/);
  assert.doesNotMatch(JSON.stringify(countySummary.counties.Madera), /6181058|6398703|6574599|madera-2026/);
});
