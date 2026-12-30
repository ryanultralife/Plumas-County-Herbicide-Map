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
const ca = WaterTests.unpack(JSON.parse(read('../data/water_tests/ca.geojson')));
const ia = JSON.parse(read('../data/water_tests/ia.geojson'));
const ri = JSON.parse(read('../data/water_tests/ri.geojson'));
const html = read('../index.html');
const iowa = read('../states/iowa/index.html');
const rhode = read('../states/rhode-island/index.html');

test('extracts are water test results, not spraying, with sites and results', () => {
  assert.equal(ca.metadata.record_type, 'water_pesticide_sample_results_not_applications');
  assert.equal(ca.features.length, 1270);
  assert.equal(ia.features.length, 100);
  assert.equal(ri.features.length, 86);
  assert.equal(ca.features.reduce((n, f) => n + f.properties.n, 0), 75153);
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
  assert.match(html, /layer==='water-tests'\|\|layer==='planned-use'\|\|layer==='caltrans'/);
  assert.match(html, /if\(!out\.county&&!out\.region\)\{SCOPE\.county=null;SCOPE\.region=null;\}/);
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

const statePages = { IA: 'iowa', RI: 'rhode-island', MN: 'minnesota', TX: 'texas', AL: 'alabama', KS: 'kansas', TN: 'tennessee', IN: 'indiana' };

test('state pages keep the spray map and add a separate water-test section', () => {
  for (const [code, slug] of Object.entries(statePages)) {
    const page = read('../states/' + slug + '/index.html');
    const spray = page.indexOf('<figure class="map">');
    const section = page.indexOf('<section class="wt-section" id="water-tests"');
    assert.ok(spray > 0 && section > spray, slug);
    assert.doesNotMatch(page, /map-static|map-live/);
    assert.doesNotMatch(page, /\?layer=water-tests/);
    assert.doesNotMatch(page, /leaflet\.js|water-tests\.js/, 'map code loads lazily');
    assert.match(page, /js\/state-water-map\.js/);
    assert.match(page, new RegExp("StateWaterMap\\.start\\(\\{state:'" + code + "', mapId:'stateMap'\\}\\)"));
    assert.match(page, /<h2 id="water-tests-title">Water test results<\/h2>/);
    assert.match(page, /<label class="wt-toggle"><input type="checkbox"/);
    assert.match(page, /class="wt-status" role="status"/);
    assert.match(page, /id="stateMap"/);
    assert.match(page, /water test results, not spraying/);
    const coverage = page.match(/<p class="wt-coverage">([^<]+)<\/p>/);
    assert.ok(coverage, slug);
    const data = JSON.parse(read('../data/water_tests/' + code.toLowerCase() + '.geojson'));
    const years = data.features.flatMap(f => [f.properties.first, f.properties.last]).filter(Boolean).map(d => d.slice(0, 4)).sort();
    assert.ok(coverage[1].includes(years[0]), slug + ' start ' + years[0]);
    assert.ok(coverage[1].includes(years.at(-1)), slug + ' end ' + years.at(-1));
  }
  assert.match(read('../states/texas/index.html'), /Buffalo Bayou area only/);
  assert.equal(StateWaterMap.parseQuery('?layer=water-tests').jump, true);
  assert.equal(StateWaterMap.parseQuery('').jump, false);
  assert.equal(StateWaterMap.parseQuery('').layer, 'water-tests');
  assert.equal(StateWaterMap.parseQuery('?layer=none').layer, 'none');
});

function fakePage(search, load) {
  const calls = { loads: 0, scrolled: 0, fit: null };
  const toggle = { checked: true, addEventListener(_, fn) { this.change = fn; } };
  const frame = { hidden: false };
  const status = { hidden: true, textContent: '' };
  const legend = { hidden: false };
  const parts = { '.wt-toggle input': toggle, '.wt-frame': frame, '.wt-status': status, '.wt-legend': legend };
  const section = { querySelector: s => parts[s], scrollIntoView() { calls.scrolled++; } };
  const map = { fitBounds(b) { calls.fit = b; }, invalidateSize() {}, closePopup() {}, remove() {} };
  const ctx = {
    location: { search },
    document: { getElementById: id => (id === 'water-tests' ? section : {}) },
    IntersectionObserver: function (fn) { calls.observe = fn; this.observe = () => {}; this.disconnect = () => {}; },
    L: { map: () => map, tileLayer: () => ({ addTo() {} }), layerGroup: () => ({ addTo() { return this; } }) },
    WaterTests: {
      load: () => { calls.loads++; return load(); },
      fill: group => { group._wtData = {}; return Promise.resolve(group); }
    }
  };
  ctx.window = ctx;
  vm.createContext(ctx);
  vm.runInContext(read('./state-water-map.js'), ctx);
  const started = ctx.StateWaterMap.start({ state: 'IA', mapId: 'stateMap' });
  return { calls, toggle, frame, status, started, api: ctx.StateWaterMap };
}

test('state water-test map loads lazily, frames the sites and reports failures', async () => {
  const lazy = fakePage('', () => Promise.resolve(ia));
  assert.equal(lazy.calls.loads, 0);
  lazy.calls.observe([{ isIntersecting: false }]);
  assert.equal(lazy.calls.loads, 0);
  lazy.calls.observe([{ isIntersecting: true }]);
  await lazy.started.loading;
  assert.equal(lazy.calls.loads, 1);
  assert.deepEqual(JSON.parse(JSON.stringify(lazy.calls.fit)), JSON.parse(JSON.stringify(StateWaterMap.siteBounds(ia.features))));
  assert.equal(lazy.frame.hidden, false);
  lazy.toggle.checked = false;
  lazy.toggle.change();
  assert.equal(lazy.frame.hidden, true);

  const jump = fakePage('?layer=water-tests', () => Promise.resolve(ia));
  assert.equal(jump.calls.scrolled, 1);
  assert.equal(jump.toggle.checked, true);
  await jump.started.loading;
  assert.equal(jump.calls.loads, 1);

  const off = fakePage('?layer=none', () => Promise.resolve(ia));
  assert.equal(off.toggle.checked, false);
  assert.equal(off.calls.loads, 0);
  off.toggle.checked = true;
  off.toggle.change();
  await off.started.loading;
  assert.equal(off.calls.loads, 1);

  const broken = fakePage('?layer=water-tests', () => Promise.reject(new Error('offline')));
  await broken.started.loading;
  assert.equal(broken.frame.hidden, true);
  assert.equal(broken.status.hidden, false);
  assert.equal(broken.status.textContent, broken.api.FAIL_TEXT);
});

test('new states have extracts, media labels and usable grouped popups', () => {
  const states = JSON.parse(read('../data/water_tests/states.json'));
  for (const code of ['MN', 'TX', 'AL', 'KS', 'TN', 'IN']) {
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

test('California drinking-water and trace popups read plainly', async () => {
  const system = ca.features.find(f => f.properties.summary_note && f.properties.n_detected > 0);
  const popup = WaterTests.popupHtml(system);
  assert.match(popup, /center of this water system/);
  assert.match(popup, /One result per chemical is shown for samples since January 2025/);
  assert.match(popup, /untreated source water/);
  assert.match(popup, /represents \d[\d,]* results?/);
  const trace = ca.features.flatMap(f => f.properties.results).find(r => r[2] === 'estimated_detect' && r[3] == null);
  const line = WaterTests.resultLine(trace);
  assert.match(line, /detected below the reporting limit<\/b>, no amount given/);
  assert.doesNotMatch(line, /null|undefined|<\/b> 0/);
  assert.equal(WaterTests.mediaLabel('Untreated well water'), 'untreated well water');
  assert.equal(WaterTests.mediaLabel('Runoff'), 'runoff sample');
  context.fetch = () => Promise.resolve({ ok: true, json: () => Promise.resolve(JSON.parse(read('../data/water_tests/ca.geojson'))) });
  const loaded = await WaterTests.load('CA');
  assert.equal(typeof loaded.features[0].properties.results[0][1], 'string');
  assert.match(WaterTests.popupHtml(loaded.features[0]), /California Department of Pesticide Regulation/);
  const groups = WaterTests.groupFeatures(ca.features, WaterTests.clusterStep(6, ca.features.length));
  assert.ok(groups.length < 200);
  const biggest = groups.reduce((a, b) => (b.features.length > a.features.length ? b : a));
  assert.ok(WaterTests.popupHtml(biggest.features).length < 600000);
});
