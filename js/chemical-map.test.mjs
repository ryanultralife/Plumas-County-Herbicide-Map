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

test('newer-records line uses program years and ranks chemical and farm-use requests first', () => {
  const src = fs.readFileSync(path.join(root, 'js/chemical-map.js'), 'utf8');
  const sandbox = { window: {}, document: { readyState: 'complete', getElementById: () => null, addEventListener: () => {} } };
  sandbox.window = sandbox;
  vm.runInNewContext(src, sandbox);
  const requests = JSON.parse(fs.readFileSync(path.join(root, 'data/records_requests.json'), 'utf8')).requests;
  const az = requests.find((r) => r.id === 'az-azda-form-1080-farm-use');
  const ct = requests.find((r) => r.id === 'ct-deep-farm-use-2013-2019');
  assert.equal(sandbox.ChemicalMap.covers2020(az), false);
  assert.equal(sandbox.ChemicalMap.covers2020(ct), false);
  assert.equal(sandbox.ChemicalMap.covers2020({
    program: 'Statewide pesticide records, 2020-present',
    notes: 'Asked in 2026 about 2013-2019'
  }), true);

  const azLine = sandbox.ChemicalMap.newerRecordsLine(requests, 'AZ', 'atrazine');
  assert.doesNotMatch(azLine, /Arizona Department of Agriculture/);
  assert.match(azLine, /^SprayMap has asked these agencies for newer pesticide records: /);

  const ctLine = sandbox.ChemicalMap.newerRecordsLine(requests, 'CT', 'atrazine');
  assert.doesNotMatch(ctLine, /Connecticut Department of Energy and Environmental Protection/);

  const txLine = sandbox.ChemicalMap.newerRecordsLine(requests, 'TX', 'atrazine');
  assert.match(txLine, /^SprayMap has asked these agencies for newer pesticide records: /);
  assert.match(txLine, /Texas Department of Agriculture \(TDA\) \(December 2026\)/);
  assert.doesNotMatch(txLine, /City of Austin|Coastal Water Authority/);
  assert.doesNotMatch(txLine, /seeking newer records and has asked/);

  const ranked = sandbox.ChemicalMap.newerRecordsLine([
    { status: 'sent', sent: '2026-12-01', county: 'Travis County, TX', agency: 'Travis County', program: 'County herbicide logs, 2020-present' },
    { status: 'sent', sent: '2026-12-02', county: 'Statewide, TX', agency: 'Texas Department of Agriculture', program: 'Applicator records, 2020-present' },
    { status: 'sent', sent: '2026-12-03', county: 'Statewide, TX', agency: 'Texas pesticide sales office', program: 'Pesticide sales reports, 2020-present' },
    { status: 'sent', sent: '2026-12-04', county: 'Statewide, TX', agency: 'Texas atrazine desk', program: 'Atrazine farm-use records, 2020-present' }
  ], 'TX', 'atrazine');
  assert.equal(
    ranked,
    'SprayMap has asked these agencies for newer pesticide records: Texas atrazine desk (December 2026); Texas pesticide sales office (December 2026); Texas Department of Agriculture (December 2026).'
  );
});
