import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';

const read = p => fs.readFileSync(new URL(p, import.meta.url), 'utf8');
const context = { window: {} };
context.window = context;
vm.createContext(context);
vm.runInContext(read('./watersheds.js'), context);
vm.runInContext(read('./timber-trends.js'), context);
vm.runInContext(read('./drinking-water-sources.js'), context);
vm.runInContext(read('./timber-harvest.js'), context);
const Watersheds = context.Watersheds;
const TimberTrends = context.TimberTrends;
const DrinkingWaterSources = context.DrinkingWaterSources;
const TimberHarvest = context.TimberHarvest;
const html = read('../index.html');

test('watershed deep links keep the huc and scale', () => {
  const q = Watersheds.parseQuery('?tab=map&layer=watersheds&huc=180102091006');
  assert.equal(q.layer, true);
  assert.equal(q.huc, '180102091006');
  assert.equal(q.scale, 'huc12');
  assert.equal(Watersheds.deepLink('180102091006', 'huc12'), '/?tab=map&layer=watersheds&scale=huc12&huc=180102091006');
  const popup = Watersheds.popupHtml({ name: 'Tectah Creek', huc: '180102091006', lbs: 12, herb_lbs: 4, applications: 3, years: '2020-2025', held_out_lbs: 2 }, 'huc12');
  assert.match(popup, /Tectah Creek/);
  assert.match(popup, /Years covered: 2020-2025/);
  assert.match(popup, /herbicide/);
  assert.match(popup, /Held-out extreme timberland/);
  assert.match(popup, /County-level-only/);
  assert.equal(Watersheds.parseQuery('?tab=data&view=watersheds&region=1801').region, '1801');
  assert.equal(Watersheds.rankingLink('1801'), '/?tab=data&view=watersheds&region=1801');
});

test('timber filters and Humboldt deep link', () => {
  const csv = 'year,county,company,chemical,huc12,watershed,pounds,applications\n2021,Humboldt,Unknown,glyphosate,180102091006,Tectah Creek,10.5,2\n2021,Plumas,Sierra Pacific,hexazinone,180201210101,Example,4,1\n';
  const rows = TimberTrends.parseCsv(csv);
  assert.equal(rows.length, 2);
  const hum = rows.filter(r => TimberTrends.matches(r, { county: 'Humboldt' }));
  assert.equal(hum.length, 1);
  assert.equal(TimberTrends.deepLink({ county: 'Humboldt' }), '/?tab=data&view=timber&county=Humboldt');
  const q = TimberTrends.parseQuery('?tab=data&view=timber&county=Humboldt');
  assert.equal(q.view, 'timber');
  assert.equal(q.county, 'Humboldt');
});

test('drinking-water overlay does not claim intake locations', () => {
  assert.match(DrinkingWaterSources.NOTE, /Exact intake locations are not public/);
  assert.equal(DrinkingWaterSources.dataUrl('CA', 'areas'), '/data/drinking_water/ca_service_areas.geojson');
  const htmlPopup = DrinkingWaterSources.popup({ properties: { name: 'Example Water', source: 'Groundwater', source_class: 'groundwater' } }, 'areas');
  assert.match(htmlPopup, /Exact intake locations are not public/);
  assert.doesNotMatch(htmlPopup, /phone|email|contact name/i);
  assert.match(DrinkingWaterSources.legendHtml('CA'), /Surface water/);
  assert.match(DrinkingWaterSources.legendHtml('CA'), /Groundwater/);
});

test('timber harvest deep link and popup name the plan fields', () => {
  const q = TimberHarvest.parseQuery('?tab=map&layer=timber-harvest&plan=1-25-00105-HUM');
  assert.equal(q.layer, true);
  assert.equal(q.plan, '1-25-00105-HUM');
  assert.equal(TimberHarvest.deepLink('1-25-00105-HUM'), '/?tab=map&layer=timber-harvest&plan=1-25-00105-HUM');
  const popup = TimberHarvest.popupHtml({ plan: '1-25-00105-HUM', units: 'A, B', timber_owner: 'Green Diamond Resource Company', status: 'Approved', approved: '2025-09-15', acres: 175.94 });
  assert.match(popup, /1-25-00105-HUM/);
  assert.match(popup, /Units: A, B/);
  assert.match(popup, /Timber owner: Green Diamond Resource Company/);
  assert.match(popup, /Approved: 2025-09-15/);
  assert.match(popup, /not a confirmed pesticide application/);
  const withUse = TimberHarvest.popupHtml(
    { plan: '1-25-00105-HUM', units: 'A', timber_owner: 'Green Diamond Resource Company', status: 'Approved', approved: '2025-09-15', acres: 175.94 },
    { records: 2, pounds: 12.5, sections: 3, window: 'Use reported from Sep 15, 2025 through 2025.', operators: [{ name: 'Green Diamond Resource Company', records: 2, pounds: 12.5, matches_owner: true }], top_products: [{ product: 'Example product', pounds: 10 }], rows: [{ date: '2025-10-01', product: 'Example product', pounds: 10, operator: 'Green Diamond Resource Company' }] }
  );
  assert.match(withUse, /Use reports carry no plan number/);
  assert.match(withUse, /about a square mile/);
  assert.match(withUse, /several nearby plans/);
  assert.match(withUse, /matches the plan owner/);
  assert.match(withUse, /3 survey sections/);
  assert.match(withUse, /Use reported from Sep 15, 2025 through 2025/);
  assert.match(withUse, /Show product and date list/);
  assert.doesNotMatch(withUse, /Other operators/);
  assert.match(TimberHarvest.popupHtml({ plan: '1-25-00105-HUM' }, { failed: true }), /could not be loaded/);
  assert.doesNotMatch(TimberHarvest.popupHtml({ plan: '1-25-00105-HUM' }, { records: 0, sections: 2, window: 'Use reported from Jan 1, 2020 through 2025.' }), /Operators:/);
});

test('numeric watershed names get a readable label', () => {
  assert.equal(Watersheds.displayName({ name: '180902062103', huc: '180902062103', parent_name: 'Salton Sea' }), 'Unnamed watershed in Salton Sea');
});

test('homepage loads the new modules and keeps the change small', () => {
  assert.match(html, /js\/watersheds\.js/);
  assert.match(html, /js\/timber-trends\.js/);
  assert.match(html, /js\/drinking-water-sources\.js/);
  assert.match(html, /js\/timber-harvest\.js/);
  assert.match(html, /Watersheds\.register/);
  assert.match(html, /TimberTrends\.mount/);
  assert.match(html, /layer=watersheds|layer==='watersheds'/);
});

test('published watershed files, once built, warn about coverage and omit county-only use', () => {
  const rankingsPath = new URL('../data/watersheds/rankings.json', import.meta.url);
  if (!fs.existsSync(rankingsPath)) return;
  const rankings = JSON.parse(fs.readFileSync(rankingsPath, 'utf8'));
  if (rankings.california_huc8_top10_herbicides) {
    assert.equal(rankings.california_huc8_top10_herbicides.length, 10);
    assert.equal(rankings.california_huc8_top10_all_pesticides.length, 10);
    assert.match(rankings.ranking_deep_link, /view=watersheds/);
    assert.match(rankings.herbicide_classification.source, /herbicide list/);
    assert.equal(rankings.year, 2025);
    assert.equal(rankings.california_huc8_2024_herbicides.length, 10);
    assert.ok(rankings.regions && rankings.regions.length > 0);
    assert.match(rankings.coverage_warning, /Only California has comparable/);
    for (const row of rankings.california_huc8_top10_herbicides) {
      assert.ok(row.name && row.huc && row.main_county);
      assert.ok(row.pounds > 0 && row.applications > 0);
      assert.equal(row.top_chemicals.length, 3);
      assert.match(row.deep_link, /huc=/);
    }
  } else {
    assert.match(rankings.warning, /Coverage differs a lot between states/);
  }
});
