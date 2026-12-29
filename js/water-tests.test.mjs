import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';

const read = p => fs.readFileSync(new URL(p, import.meta.url), 'utf8');
const context = { window: {} };
context.window = context;
vm.createContext(context);
vm.runInContext(read('./water-tests.js'), context);
vm.runInContext(read('./state-water-map.js'), context);
const WaterTests = context.WaterTests;
const StateWaterMap = context.StateWaterMap;
const ca = JSON.parse(read('../data/water_tests/ca.geojson'));
const ia = JSON.parse(read('../data/water_tests/ia.geojson'));
const ri = JSON.parse(read('../data/water_tests/ri.geojson'));
const html = read('../index.html');
const iowa = read('../states/iowa/index.html');
const rhode = read('../states/rhode-island/index.html');

test('extracts are water test results, not spraying, with sites and results', () => {
  assert.equal(ca.metadata.record_type, 'water_pesticide_sample_results_not_applications');
  assert.equal(ca.features.length, 64);
  assert.equal(ia.features.length, 84);
  assert.equal(ri.features.length, 104);
  assert.equal(ca.features.reduce((n, f) => n + f.properties.n, 0), 3681);
  assert.equal(ia.features.reduce((n, f) => n + f.properties.n, 0), 38005);
  const riResults = ri.features.reduce((n, f) => n + f.properties.n, 0);
  assert.equal(riResults, 2938);
  const riAnalytes = ri.features.flatMap(f => f.properties.results.map(r => String(r[1]).toLowerCase()));
  assert.equal(riAnalytes.includes('biphenyl'), false);
  assert.equal(riAnalytes.includes('naphthalene'), false);
});

test('popups say water test results, not spraying, and never show a non-detect as zero', () => {
  for (const data of [ca, ia, ri]) {
    for (const feature of data.features) {
      const popup = WaterTests.popupHtml(feature);
      assert.match(popup, /Water test results, not spraying/);
      assert.match(popup, /not counted in the map/);
      assert.doesNotMatch(popup, /pounds applied|was sprayed|acres total/i);
      const nondetects = feature.properties.results.filter(r => r[2] === 'non_detect');
      if (nondetects.length) {
        assert.match(popup, /not detected|No pesticide detection|Not detected/);
        assert.doesNotMatch(popup, /not detected<\/b> 0/);
      }
      for (const row of nondetects) {
        const line = WaterTests.resultLine(row);
        assert.match(line, /not detected/);
        assert.doesNotMatch(line, /not detected<\/b> 0/);
      }
    }
  }
});

test('reported zeros stay reported as 0, and units stay as reported', () => {
  const riZero = ri.features.flatMap(f => f.properties.results).find(r => r[2] === 'reported_zero');
  assert.ok(riZero, 'Rhode Island keeps documented reported zeros');
  const line = WaterTests.resultLine(riZero);
  assert.match(line, /reported as 0/);
  const zeroPopup = WaterTests.popupHtml(ri.features.find(f => f.properties.results.some(r => r[2] === 'reported_zero')));
  assert.match(zeroPopup, /Reported as 0/);
  assert.match(zeroPopup, /did not say not detected/);
  assert.match(line, new RegExp(riZero[4].replace(/[.*+?^${}()|[\]\\]/g, '\\$&')));
});

test('low zoom groups nearby sites so thousands of results stay usable', () => {
  assert.equal(WaterTests.clusterStep(6), 0.12);
  const groups = WaterTests.groupFeatures(ia.features, WaterTests.clusterStep(6));
  assert.ok(groups.length < ia.features.length);
});

test('California map wires an on-by-default water-test layer and a layer link', () => {
  assert.match(html, /js\/water-tests\.js/);
  assert.match(html, /WaterTests\.LAYER_LABEL/);
  assert.match(html, /waterTestsG\._keep=true/);
  const layerCall = html.match(/reg\(WaterTests\.LAYER_LABEL[\s\S]{0,180}/);
  assert.ok(layerCall, 'water-test layer is registered');
  assert.match(layerCall[0], /,\s*true\)/);
  assert.match(html, /layer=water-tests|out\.layer=layer/);
  assert.match(html, /fitWaterTests/);
  assert.match(html, /Water test results/);
});

test('Iowa and Rhode Island pages have a reusable interactive map and layer link', () => {
  for (const page of [iowa, rhode]) {
    assert.match(page, /js\/water-tests\.js/);
    assert.match(page, /js\/state-water-map\.js/);
    assert.match(page, /id="stateMap"/);
    assert.match(page, /\?layer=water-tests/);
    assert.match(page, /water test results, not spraying/);
  }
  assert.equal(StateWaterMap.parseQuery('?layer=water-tests').layer, 'water-tests');
  assert.equal(StateWaterMap.parseQuery('').layer, 'water-tests');
  assert.equal(StateWaterMap.parseQuery('?layer=none').layer, 'none');
});
