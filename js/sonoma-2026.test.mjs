import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';

const read = p => fs.readFileSync(new URL(p, import.meta.url), 'utf8');
const context = { window: {}, SCOPE: { county: 'Sonoma', place: null } };
context.window = context;
vm.createContext(context);
vm.runInContext(read('./county-2026-summary.js'), context);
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

test('published JSON keeps the accepted-only figures and names all pesticides', () => {
  assert.equal(data.county, 'Sonoma');
  assert.equal(data.year, 2026);
  assert.match(data.title, /all pesticides/i);
  assert.equal(data.totals.rows, 64674);
  assert.equal(data.totals.lbs_ai, 2404337.56);
  assert.equal(data.totals.date_start, '2026-01-01');
  assert.equal(data.totals.date_end, '2026-11-24');
  assert.equal(data.totals.rows_without_amount, 17237);
  assert.equal(data.totals.rows_without_amount_by_reason.withheld_implausible_quantity, 31);
  assert.equal(data.withheld_outliers.in_headline, 31);
  assert.equal(data.withheld_outliers.outside_headline, 4);
  assert.equal(data.not_yet_accepted.rows, 984);
  assert.equal(data.not_yet_accepted.lbs_ai, 12737.67);
  assert.equal(data.not_yet_accepted.added_to_application_total, false);
  assert.equal(data.rejected_no_accepted_report.rows, 684);
  assert.equal(data.rejected_no_accepted_report.lbs_ai, 5667.97);
  assert.equal(data.rejected_no_accepted_report.added_to_application_total, false);
  assert.equal(data.by_month.length, 11);
  assert.equal(data.top_crops, undefined);
  assert.equal(data.monthly_summaries.added_to_application_total, false);
  assert.equal(data.monthly_summaries.accepted.rows, 11139);
  assert.equal(data.monthly_summaries.accepted.lbs_ai, 90815.58);
  assert.deepEqual(data.monthly_summaries.accepted.months_covered, ['2026-01', '2026-11']);
  assert.match(data.method.pounds, /standard product rates first/);
  assert.match(data.method.pounds, /median rate state records show for the same product and unit in Sonoma County/);
  assert.equal(data.coverage.application_dates.end, '2026-11-24');
});

test('month rows add up to the headline and published month pounds stay unchanged', () => {
  const rows = data.by_month.reduce((sum, row) => sum + row.rows, 0);
  const pounds = data.by_month.reduce((sum, row) => sum + cents(row.lbs_ai), 0);
  assert.equal(rows, 64674);
  assert.equal(data.totals.rows, 64674);
  assert.equal(cents(data.totals.lbs_ai), cents(2404337.56));
  // Month pounds may differ from the headline by a few cents of rounding.
  assert.ok(Math.abs(pounds - cents(data.totals.lbs_ai)) <= 5);
});

test('card counts accepted reports only and keeps other reports outside the total', () => {
  const card = Sonoma2026.html(data);
  assert.match(card, /id="sonoma2026Card"/);
  assert.match(card, /all pesticides, not only herbicides/i);
  assert.match(card, /not on the map yet/);
  assert.match(card, /January 1 to November 24, 2026/);
  assert.match(card, /drops sharply after July/);
  assert.match(card, /later months are probably incomplete/);
  assert.match(card, /64,674/);
  assert.match(card, /2,404,337\.56 lb/);
  assert.match(card, /17,237/);
  assert.match(card, /Accepted use report rows/);
  assert.match(card, /Rows with no pounds shown/);
  assert.match(card, /have no pounds shown/);
  assert.match(card, /adjuvant or spreader lines with no active ingredient/);
  assert.match(card, /7 rows for products whose state records give conflicting pounds for the same unit/);
  assert.match(card, /Not counted: 984 rows from reports not yet accepted \(12,737\.67 lb\)/);
  assert.match(card, /Not counted: 684 rows from rejected reports with no accepted replacement \(5,667\.97 lb\)/);
  assert.match(card, /31 accepted rows, and 4 more in the rejected rows, are left out of the pounds because they are far above the usual rate for the same product/);
  assert.equal((card.match(/far above the usual rate/g) || []).length, 1);
  assert.doesNotMatch(card, /31 amounts in the counted reports/);
  assert.match(card, /78 counted rows match another accepted row except for the crop or site, and are counted as reported/);
  assert.doesNotMatch(card, /December 23/);
  assert.doesNotMatch(card, /waiting for the county|until the county says/);
  assert.doesNotMatch(card, /66,342|2,422,743/);
  assert.doesNotMatch(card, /Rows with no amount/);
  assert.doesNotMatch(card, /Crops and sites/);
  assert.doesNotMatch(card, /hold_reason|sonoma_2026_/);
});

test('monthly summaries stay in a separate section and use accepted figures', () => {
  const card = Sonoma2026.html(data);
  const monthlyAt = card.indexOf('id="sonoma2026MonthlyCard"');
  const applicationAt = card.indexOf('id="sonoma2026Card"');
  assert.ok(applicationAt >= 0 && monthlyAt > applicationAt);
  assert.match(card, /never added to the application total above/);
  assert.match(card, /Accepted monthly summary reports only/);
  assert.match(card, /January through November 2026/);
  assert.match(card, /11,139/);
  assert.match(card, /90,815\.58 lb/);
  assert.match(card, /181,329/);
  assert.match(card, /Applications reported/);
  assert.match(card, /Top products in accepted monthly summaries/);
  assert.match(card, /443 accepted monthly summary rows have no pounds shown/);
  assert.doesNotMatch(card, /1,031 monthly summary reports have not yet been accepted/);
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
  assert.match(html, /js\/county-2026-summary\.js/);
  assert.match(html, /js\/sonoma-2026\.js/);
  assert.match(html, /sonoma2026Slot/);
  assert.match(html, /Sonoma2026\.mount/);
  assert.match(html, /Sonoma2026\.syncLink/);
  assert.match(html, /Sonoma2026\.load/);
  assert.match(html, /Sonoma2026\.afterRender/);
  assert.match(html, /js\/madera-2026\.js/);
  assert.match(counting, /temporary Sonoma County 2026 pesticide-use summary is outside map totals/i);
  assert.match(counting, /counts only reports the county has accepted/i);
  assert.match(counting, /Accepted monthly summaries are shown separately/);
  assert.match(counting, /temporary Madera County 2026 pesticide-use summary is outside map totals/i);
  assert.match(workflow, /js\/sonoma-2026\.test\.mjs/);
  assert.match(workflow, /js\/madera-2026\.test\.mjs/);
  const loads = ingest.loads || ingest;
  const blob = JSON.stringify(loads);
  assert.doesNotMatch(blob, /sonoma-2026|2404337\.56|2422743\.2/);
  assert.doesNotMatch(JSON.stringify(countySummary.counties.Sonoma), /2404337|2422743|sonoma-2026/);
});
