import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const context = {};
vm.createContext(context);
vm.runInContext(fs.readFileSync(path.join(root, 'js/ingest-log.js'), 'utf8'), context);
const Log = context.SprayIngestLog;
const ingest = JSON.parse(fs.readFileSync(path.join(root, 'data/ingest_log.json'), 'utf8'));
const indexHtml = fs.readFileSync(path.join(root, 'index.html'), 'utf8');
const statesHtml = fs.readFileSync(path.join(root, 'states/index.html'), 'utf8');
const switcher = fs.readFileSync(path.join(root, 'js/state-switcher.js'), 'utf8');

test('missing state means California and multi-state is not California', () => {
  assert.equal(Log.isCaliforniaLoad({ counties: ['Nevada'] }), true);
  assert.equal(Log.isCaliforniaLoad({ state: 'CA', counties: ['Placer'] }), true);
  assert.equal(Log.isCaliforniaLoad({ state: 'NV', counties: ['Washoe'] }), false);
  assert.equal(Log.isCaliforniaLoad({ state: ['ND', 'MN'] }), false);
  assert.equal(Log.coversState({ state: ['ND', 'MN'] }, 'MN'), true);
  assert.equal(Log.coversState({ state: 'OR' }, 'CA'), false);
});

test('California consumers keep only California loads', () => {
  const california = ingest.loads.filter(Log.isCaliforniaLoad);
  const outside = ingest.loads.filter(Log.isOutOfStateLoad);
  assert.ok(california.length >= 68);
  assert.ok(outside.length >= 60);
  assert.equal(california.length + outside.length, ingest.loads.length);
  for (const row of california) {
    assert.ok(Log.isCaliforniaLoad(row));
    assert.ok(Array.isArray(row.counties) && row.counties.length);
  }
  const nevadaCounty = california.filter((row) => (row.counties || []).includes('Nevada'));
  const nevadaState = outside.filter((row) => Log.coversState(row, 'NV'));
  assert.ok(nevadaCounty.every(Log.isCaliforniaLoad));
  assert.ok(nevadaState.every((row) => !Log.isCaliforniaLoad(row)));
});

test('non-application kinds stay out of application totals', () => {
  for (const row of ingest.loads.filter(Log.isOutOfStateLoad)) {
    if (row.kind !== 'applications') assert.equal(Log.countsTowardApplications(row), false);
  }
  assert.equal(Log.countsTowardApplications({ kind: 'water_tests' }), false);
  assert.equal(Log.countsTowardApplications({ kind: 'map_layer' }), false);
  assert.equal(Log.countsTowardApplications({ kind: 'state_figures' }), false);
  assert.equal(Log.countsTowardApplications({ kind: 'other' }), false);
  assert.equal(Log.countsTowardApplications({ kind: 'applications' }), true);
});

test('staging source ids can be deduplicated against staging.sources', () => {
  const seen = new Set();
  for (const row of ingest.loads) {
    for (const id of Log.stagingIds(row)) {
      assert.equal(seen.has(id), false, 'duplicate staging source id ' + id);
      seen.add(id);
    }
  }
  assert.ok(seen.size > 0);
});

test('California bubble filters to California loads', () => {
  assert.match(indexHtml, /function _nbIsCalifornia/);
  assert.match(indexHtml, /_nbIsCalifornia\(l\)&&_nbInScope/);
  const filters = indexHtml.match(/_nbIsCalifornia\(l\)&&_nbInScope/g) || [];
  assert.equal(filters.length, 2);
});

test('states gallery and shared script show out-of-state additions', () => {
  assert.match(statesHtml, /id="recent-additions"/);
  assert.match(statesHtml, /js\/ingest-recent\.js/);
  assert.match(switcher, /loadRecentAdditions/);
  assert.match(switcher, /ingest-recent\.js/);
});
