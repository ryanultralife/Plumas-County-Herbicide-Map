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
  assert.equal(ca.features.length, 379);
  assert.equal(ia.features.length, 100);
  assert.equal(ri.features.length, 86);
  assert.equal(ca.features.reduce((n, f) => n + f.properties.n, 0), 13825);
  assert.equal(ia.features.reduce((n, f) => n + f.properties.n, 0), 54134);
  const riResults = ri.features.reduce((n, f) => n + f.properties.n, 0);
  assert.equal(riResults, 2934);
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
  assert.match(html, /waterTestsG\._keep=true/);
  assert.match(html, /Water test results &mdash; pesticide samples, not spraying/);
  assert.doesNotMatch(html, /CEDEN \(Plumas\)/);
  assert.match(html, /WaterTests\.fill\(g, map, 'CA'\)/);
  assert.match(html, /layer==='water-tests'/);
  assert.match(html, /_waterTestsFramed/);
  assert.match(html, /embeds: no donate or sign-up prompt/);
  assert.match(html, /fitWaterTests/);
  assert.match(html, /ceden_plumas\.json/);
});

test('large-site popups name the pesticides that were not detected, newest detections first', () => {
  const site = ia.features.find(f => f.properties.n > 40 && f.properties.n_detected > 0);
  assert.ok(site, 'Iowa has a site with more than 40 results');
  const popup = WaterTests.popupHtml(site);
  assert.match(popup, /Pesticides not detected:/);
  const detected = new Set(site.properties.results.filter(r => r[2] === 'detect' || r[2] === 'estimated_detect').map(r => r[1]));
  const listed = popup.split('Pesticides not detected:')[1].split('</div>')[0];
  for (const name of detected) assert.equal(listed.includes(name), false, name);
  const detects = site.properties.results.filter(r => r[2] === 'detect' || r[2] === 'estimated_detect');
  const dates = detects.map(r => r[0]).sort();
  const newest = WaterTests.resultLine([dates.at(-1), detects[0][1], 'detect', '1', 'ug/L', '']);
  const oldest = WaterTests.resultLine([dates[0], detects[0][1], 'detect', '1', 'ug/L', '']);
  const newestLabel = newest.slice(newest.indexOf('('), newest.indexOf(')') + 1);
  const oldestLabel = oldest.slice(oldest.indexOf('('), oldest.indexOf(')') + 1);
  if (dates[0] !== dates.at(-1)) {
    assert.ok(popup.indexOf(newestLabel) >= 0);
    assert.ok(popup.indexOf(newestLabel) < popup.indexOf(oldestLabel) || popup.indexOf(oldestLabel) < 0);
  }
});

test('Iowa and Rhode Island pages have a reusable interactive map and layer link', () => {
  const more = ['minnesota', 'texas', 'alabama', 'kansas', 'tennessee'].map(s => read('../states/' + s + '/index.html'));
  for (const page of [iowa, rhode, ...more]) {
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

test('new states have extracts, media labels and usable grouped popups', () => {
  const states = JSON.parse(read('../data/water_tests/states.json'));
  for (const code of ['MN', 'TX', 'AL', 'KS', 'TN']) {
    assert.ok(states[code], code);
    const data = JSON.parse(read('../data/water_tests/' + code.toLowerCase() + '.geojson'));
    assert.ok(data.features.length > 0, code);
    const groups = WaterTests.groupFeatures(data.features, WaterTests.clusterStep(6));
    const biggest = groups.reduce((a, b) => (b.features.length > a.features.length ? b : a));
    const popup = WaterTests.popupHtml(biggest.features);
    assert.match(popup, /not counted in the map/);
    if (biggest.features.length > 2) assert.match(popup, /<details/);
    assert.ok(popup.length < 400000, code + ' ' + popup.length);
  }
  assert.equal(WaterTests.mediaLabel('Rainwater'), 'rainwater');
  assert.equal(WaterTests.mediaLabel('Spring water'), 'spring water');
  assert.equal(WaterTests.mediaLabel('Well water'), 'well water');
  assert.match(WaterTests.resultLine(['2024-01-01', 'Atrazine', 'estimated', '1.2', 'ug/L', 'Water']), /detected, estimated value/);
});
