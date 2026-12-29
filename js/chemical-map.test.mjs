import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import vm from 'node:vm';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const index = JSON.parse(fs.readFileSync(path.join(root, 'data/chemical_links_index.json'), 'utf8'));

test('chemical index lists live pages and county figures', () => {
  assert.ok(index.page_count >= 300);
  assert.equal(index.pages.length, index.page_count);
  const tx = index.pages.find((p) => p.state === 'TX' && p.chem === 'atrazine');
  assert.equal(tx.high_lb, 22698080);
  assert.equal(tx.low_lb, 21348805);
  assert.deepEqual(index.counties.TX.atrazine['453'].slice(0, 2), [168713, 171007]);
  const pa = index.pages.find((p) => p.state === 'PA' && p.chem === 'glyphosate');
  assert.equal(pa.high_lb, 17324341);
  assert.deepEqual(index.counties.PA.glyphosate['071'].slice(0, 2), [1559939, 1575390]);
  assert.ok(index.california.glyphosate);
  assert.equal(index.reconcile_farm_use_estimates.mismatches, 0);
  assert.match(index.county_array.usgs, /low_lb, high_lb, first_year, last_year, missing_low_years, latest_year_high_lb/);
  const caDicamba = index.pages.find((p) => p.scope === 'california' && p.chem === 'dicamba');
  assert.ok(caDicamba.lb > 250000);
  assert.equal(caDicamba.latest_year, 2025);
  assert.match(index.county_array.california, /2020-2025/);
});

test('chemical pages keep unique preview images and state pages keep theirs', () => {
  const txChem = fs.readFileSync(path.join(root, 'states/texas/chemicals/atrazine/index.html'), 'utf8');
  assert.match(txChem, /twitter:card" content="summary_large_image"/);
  assert.match(txChem, /states\/maps\/chemicals\/tx-atrazine\.png/);
  const tx = fs.readFileSync(path.join(root, 'states/texas/index.html'), 'utf8');
  assert.match(tx, /states\/maps\/tx\.png/);
  assert.doesNotMatch(tx, /states\/maps\/chemicals\/tx-atrazine\.png/);
  assert.match(tx, /\/states\/texas\/chemicals\/atrazine\//);
  const us = fs.readFileSync(path.join(root, 'chemicals/atrazine/index.html'), 'utf8');
  assert.match(us, /chemicals\/maps\/atrazine\.png/);
  assert.match(us, /2013–2019 \(2018–19 preliminary\)/);
  assert.match(us, /newest county-level estimates published/);
  assert.match(us, /March 2027/);
  assert.match(us, /≤ .+ lb/);
  const ca = fs.readFileSync(path.join(root, 'chemicals/dicamba/california/index.html'), 'utf8');
  assert.match(ca, /DIGLYCOLAMINE SALT OF 3,6-DICHLORO-O-ANISIC ACID/);
  assert.match(ca, /Combined names: [^<]*; /);
});

test('county lookup helper matches Travis', () => {
  const src = fs.readFileSync(path.join(root, 'js/chemical-map.js'), 'utf8');
  const sandbox = { window: {}, document: { readyState: 'complete', getElementById: () => null, addEventListener: () => {} } };
  sandbox.window = sandbox;
  vm.runInNewContext(src, sandbox);
  const hit = sandbox.ChemicalMap.findCounty(
    [{ fips: '48453', name: 'Travis County', state: 'TX' }],
    'Travis',
    'TX'
  );
  assert.equal(hit.fips, '48453');
});
