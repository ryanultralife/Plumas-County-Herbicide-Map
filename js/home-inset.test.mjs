import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';

const read = p => fs.readFileSync(new URL(p, import.meta.url), 'utf8');
const context = { window: {} };
context.window = context;
vm.createContext(context);
vm.runInContext(read('./home-inset.js'), context);
const HomeInset = context.HomeInset;
const html = read('../index.html');
const preview = JSON.parse(read('../data/water_tests/preview.json'));
const planned = JSON.parse(read('../data/planned_use/planned_use.geojson'));
const caltrans = JSON.parse(read('../data/caltrans/work_orders.geojson'));

test('homepage preview is no longer a single button and keeps valid controls', () => {
  assert.match(html, /id="homeInsetMap"/);
  assert.match(html, /js\/home-inset\.js/);
  assert.match(html, /id="homeInsetPause"/);
  assert.match(html, /data-home-inset-view="spray"/);
  assert.match(html, /data-home-inset-view="water-ca"/);
  assert.match(html, /data-home-inset-view="planned"/);
  assert.match(html, /data-home-inset-view="caltrans"/);
  assert.match(html, /data-home-inset-view="water-us"/);
  assert.doesNotMatch(html, /<button type="button" class="hm-inset"/);
  assert.match(html, /HomeInset\.start/);
  assert.match(html, /prefers-reduced-motion/);
});

test('homepage preview reads the lightweight water-test file, not the full extracts', () => {
  const src = read('./home-inset.js');
  assert.match(src, /data\/water_tests\/preview\.json/);
  assert.doesNotMatch(src, /water_tests\/ca\.geojson/);
  assert.doesNotMatch(src, /water_tests\/ia\.geojson/);
  assert.doesNotMatch(src, /water_tests\/ri\.geojson/);
  assert.equal(HomeInset.PREVIEW_URL, 'data/water_tests/preview.json');
});

test('captions use real counts and keep plans, work orders, and water tests out of spray totals', () => {
  const cap = HomeInset.captions();
  const spray = cap.spray(3000);
  const water = cap.waterCa(preview.states.CA.sites, preview.states.CA.results);
  const plannedCap = cap.planned(planned.features.length);
  const roadside = HomeInset.sanDiegoRoadside(caltrans.features);
  const calCap = cap.caltrans(roadside.length);
  const states = HomeInset.previewStates(preview);
  const sites = states.reduce((n, s) => n + s.sites, 0);
  const us = cap.waterUs(states.length, sites);

  assert.match(spray, /3,000 most-sprayed/);
  assert.match(water, new RegExp(preview.states.CA.sites.toLocaleString('en-US')));
  assert.match(water, /results/);
  assert.match(water, /Not spraying/);
  assert.doesNotMatch(water, /monitoring results/);
  assert.match(plannedCap, /forest herbicide plans/);
  assert.doesNotMatch(plannedCap, /planned forest herbicide plans/);
  assert.match(plannedCap, /Not confirmed spraying/);
  assert.doesNotMatch(plannedCap, /most-sprayed|pounds reported/);
  assert.match(calCap, /work orders/);
  assert.match(calCap, /San Diego County/);
  assert.match(calCap, /Not confirmed spraying/);
  assert.doesNotMatch(calCap, /most-sprayed|pounds reported|locations/);
  assert.equal(roadside.length, caltrans.features.filter(f => f.properties.county === 'San Diego' && f.properties.activity === 'C21040').length);
  assert.ok(roadside.every(f => f.properties.county !== 'Imperial'));
  assert.match(us, /water-test sites in/);
  assert.match(us, /Not spraying/);
  assert.doesNotMatch(us, /Monitoring results/);
  assert.ok(roadside.length > 0);
  assert.ok(states.length >= 1);
  assert.equal(preview.states.CA.sites, 1270);
  assert.equal(preview.states.CA.results, 75153);
  assert.equal(sites, 1836);
});

test('regional framing comes from the view data', () => {
  const caPts = preview.states.CA.points.map(pt => [pt[1], pt[0]]);
  const caBounds = HomeInset.boundsOf(caPts);
  assert.ok(caBounds[0][0] < caBounds[1][0]);
  assert.ok(caBounds[0][1] < caBounds[1][1]);
  assert.ok(caBounds[1][0] > 41);
  const clustered = HomeInset.clusterPreviewPoints(preview.states.CA.points, 0.16);
  assert.ok(clustered.length < preview.states.CA.points.length);
  assert.ok(clustered.length > 20);
  const plannedBounds = HomeInset.boundsOf(HomeInset.featurePoints(planned.features));
  assert.ok(plannedBounds);
  const sd = HomeInset.sanDiegoRoadside(caltrans.features);
  const sdBounds = HomeInset.boundsOf(HomeInset.featurePoints(sd));
  assert.ok(sdBounds[0][0] > 32 && sdBounds[1][0] < 34);
  assert.ok(sd.every(f => f.properties.county === 'San Diego' && f.properties.activity === 'C21040'));
});

test('preview clicks open the matching map layer or the states gallery', () => {
  assert.equal(HomeInset.hrefFor('spray'), '?tab=map');
  assert.equal(HomeInset.hrefFor('water-ca'), '?tab=map&layer=water-tests');
  assert.equal(HomeInset.hrefFor('planned'), '?tab=map&layer=planned-use');
  assert.equal(HomeInset.hrefFor('caltrans'), '?tab=map&layer=caltrans');
  assert.equal(HomeInset.hrefFor('water-us'), '/states/');
  assert.match(html, /layer==='planned-use'/);
  assert.match(html, /if\(!out\.county&&!out\.region\)\{SCOPE\.county=null;SCOPE\.region=null;\}/);
  assert.match(html, /layer==='caltrans'/);
  assert.match(html, /fitPlannedUse/);
  assert.match(html, /fitCaltransPreview/);
});
