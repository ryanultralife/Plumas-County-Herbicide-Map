import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';

const read = p => fs.readFileSync(new URL(p, import.meta.url), 'utf8');
const context = { window: {}, SCOPE: { county: 'Sonoma', place: null } };
context.window = context;
vm.createContext(context);
vm.runInContext(read('./sonoma-2026.js'), context);
const Sonoma2026 = context.Sonoma2026;
const data = JSON.parse(read('../data/sonoma-2026.json'));
const html = read('../index.html');
const counting = read('../docs/counting-rules.md');
const workflow = read('../.github/workflows/application-counts.yml');
const ingest = JSON.parse(read('../data/ingest_log.json'));
const countySummary = JSON.parse(read('../data/county_summary.json'));

function cents(n) {
  return Math.round(+n * 100);
}

test('published JSON keeps the finished figures and names all pesticides', () => {
  assert.equal(data.county, 'Sonoma');
  assert.equal(data.year, 2026);
  assert.match(data.title, /all pesticides/i);
  assert.equal(data.totals.rows, 66342);
  assert.equal(data.totals.lbs_ai, 2422743.2);
  assert.equal(data.totals.date_start, '2026-01-01');
  assert.equal(data.totals.date_end, '2026-12-23');
  assert.equal(data.totals.rows_without_amount, 17644);
  assert.equal(data.totals.rows_without_amount_by_reason.withheld_implausible_quantity, 35);
  assert.equal(data.by_month.length, 12);
  assert.equal(data.top_crops, undefined);
  assert.equal(data.monthly_summaries.added_to_application_total, false);
  assert.equal(data.monthly_summaries.accepted.rows, 11139);
  assert.equal(data.monthly_summaries.accepted.lbs_ai, 90815.58);
  assert.deepEqual(data.monthly_summaries.accepted.months_covered, ['2026-01', '2026-11']);
  assert.match(data.method.pounds, /standard product rates first/);
  assert.match(data.method.pounds, /median rate state records show for the same product and unit in Sonoma County/);
  assert.doesNotMatch(data.method.pounds, /\brepo\b|rate tables|\bPUR\b/i);
});

test('month rows and pounds add up to the headline', () => {
  const rows = data.by_month.reduce((sum, row) => sum + row.rows, 0);
  const pounds = data.by_month.reduce((sum, row) => sum + cents(row.lbs_ai), 0);
  assert.equal(rows, 66342);
  assert.equal(pounds, cents(2422743.2));
  assert.equal(data.totals.rows, 66342);
  assert.equal(cents(data.totals.lbs_ai), cents(2422743.2));
});

test('card shows county reports, dates, incomplete later months, and no crops table', () => {
  const card = Sonoma2026.html(data);
  assert.match(card, /id="sonoma2026Card"/);
  assert.match(card, /reports from the county/i);
  assert.match(card, /all pesticides/i);
  assert.match(card, /not only herbicides/);
  assert.match(card, /not on the map yet/);
  assert.match(card, /January 1 to December 23, 2026/);
  assert.match(card, /drops sharply after July/);
  assert.match(card, /later months are probably incomplete/);
  assert.match(card, /66,342/);
  assert.match(card, /2,422,743\.20 lb/);
  assert.match(card, /17,644/);
  assert.match(card, /reported use rows/i);
  assert.match(card, /Rows with no pounds shown/);
  assert.match(card, /have no pounds shown/);
  assert.match(card, /adjuvant or spreader lines with no active ingredient/);
  assert.match(card, /7 rows for products whose state records give conflicting pounds for the same unit/);
  assert.match(card, /could not be converted to pounds/);
  assert.doesNotMatch(card, /Rows with no amount/);
  assert.doesNotMatch(card, /have no pound amount/);
  assert.doesNotMatch(card, /reported amount did not match a consistent rate/);
  assert.match(card, /has not yet accepted \(984 rows, 12,737\.67 pounds\)/);
  assert.match(card, /rejected reports with no accepted replacement \(684 rows, 5,667\.97 pounds\)/);
  assert.match(card, /35 reported amounts are left out of the pounds/);
  assert.match(card, /far above the county's usual rate for the same product and are being checked/);
  assert.doesNotMatch(card, /Crops and sites/);
  assert.doesNotMatch(card, /applications on the map/i);
  assert.doesNotMatch(card, /year-over-year|compared with 2025|% change/i);
});

test('monthly summaries stay in a separate section and use accepted figures', () => {
  const card = Sonoma2026.html(data);
  const monthlyAt = card.indexOf('id="sonoma2026MonthlyCard"');
  const applicationAt = card.indexOf('id="sonoma2026Card"');
  assert.ok(applicationAt >= 0 && monthlyAt > applicationAt);
  assert.match(card, /never added to the application total above/);
  assert.match(card, /only the monthly summary reports the county has accepted/);
  assert.match(card, /January through November 2026/);
  assert.match(card, /11,139/);
  assert.match(card, /90,815\.58 lb/);
  assert.match(card, /181,329/);
  assert.match(card, /1,031 monthly summary reports have not yet been accepted/);
  assert.match(card, /443 accepted monthly summary rows have no pounds shown/);
  assert.doesNotMatch(card, /2,513,558/);
});

test('tidies doubled spaces in product names for display only', () => {
  assert.equal(
    Sonoma2026.displayName('SPECIAL ELECTRIC REFINED SUPER-ADHESIVE DUSTING  SULFUR'),
    'SPECIAL ELECTRIC REFINED SUPER-ADHESIVE DUSTING SULFUR'
  );
  const card = Sonoma2026.html(data);
  assert.match(card, /SPECIAL ELECTRIC REFINED SUPER-ADHESIVE DUSTING SULFUR/);
  assert.doesNotMatch(card, /DUSTING  SULFUR/);
  assert.equal(data.top_products[0].name, 'SPECIAL ELECTRIC REFINED SUPER-ADHESIVE DUSTING  SULFUR');
});

test('card wording stays plain and escapes JSON text', () => {
  const card = Sonoma2026.html(data);
  assert.match(card, /standard product rates first/);
  assert.match(card, /median rate state records show for the same product and unit in Sonoma County/);
  assert.doesNotMatch(card, /\brepo\b|rate tables|\bPUR\b|load_accepted|load_not_yet|lbs_ai|rows_without_amount|status code/i);
  const dirty = {
    ...data,
    title: 'Sonoma <script>alert(1)</script>',
    source: 'County "Ag" & Commissioner'
  };
  const escaped = Sonoma2026.html(dirty);
  assert.match(escaped, /Sonoma &lt;script&gt;alert\(1\)&lt;\/script&gt;/);
  assert.match(escaped, /County &quot;Ag&quot; &amp; Commissioner/);
  assert.doesNotMatch(escaped, /<script>alert\(1\)<\/script>/);
});

test('shows only for Sonoma with no place selected', () => {
  context.SCOPE = { county: 'Sonoma', place: null };
  assert.equal(Sonoma2026.shouldShow(), true);
  context.SCOPE = { county: 'Sonoma', place: 'santa-rosa' };
  assert.equal(Sonoma2026.shouldShow(), false);
  context.SCOPE = { county: 'Madera', place: null };
  assert.equal(Sonoma2026.shouldShow(), false);
  context.SCOPE = { county: 'Fresno', place: null };
  assert.equal(Sonoma2026.shouldShow(), false);
  context.SCOPE = { county: null, place: null };
  assert.equal(Sonoma2026.shouldShow(), false);
});

test('homepage hooks stay small and the summary stays out of map totals', () => {
  assert.match(html, /js\/sonoma-2026\.js/);
  assert.match(html, /sonoma2026Slot/);
  assert.match(html, /Sonoma2026\.mount/);
  assert.match(html, /Sonoma2026\.syncLink/);
  assert.match(html, /Sonoma2026\.load/);
  assert.match(html, /Sonoma2026\.afterRender/);
  assert.match(html, /js\/madera-2026\.js/);
  assert.match(counting, /temporary Sonoma County 2026 pesticide-use summary is outside map totals/i);
  assert.match(counting, /temporary Madera County 2026 pesticide-use summary is outside map totals/i);
  assert.match(workflow, /js\/sonoma-2026\.test\.mjs/);
  assert.match(workflow, /js\/madera-2026\.test\.mjs/);
  const loads = ingest.loads || ingest;
  const blob = JSON.stringify(loads);
  assert.doesNotMatch(blob, /sonoma-2026|2422743\.2/);
  assert.doesNotMatch(JSON.stringify(countySummary.counties.Sonoma), /2422743|sonoma-2026/);
});
