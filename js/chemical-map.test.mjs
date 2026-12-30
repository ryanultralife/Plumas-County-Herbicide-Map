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
  const ct = requests.find((r) => r.id === 'ct-deep-farm-use-2013-2019');
  // Fixed fixtures: the Arizona assertions must not depend on the live tracker row.
  const az = {
    id: 'az-azda-form-1080-farm-use',
    agency: 'Arizona Department of Agriculture (AZDA), Custodian of Records',
    county: 'Statewide, AZ',
    program: 'Pesticide use data from Form 1080 reports for atrazine, 2013-01-01 to present, including 2020-present',
    status: 'sent',
    sent: '2026-12-29',
    notes: 'Asked about 2013-present'
  };
  const azOriginal = { ...az, sent: '2026-12-27', program: 'Pesticide use data from Form 1080 reports for atrazine, 2013-01-01 to 2019-12-31', notes: 'Asked in 2026 about 2013-2019' };
  const azDrafted = { ...az, status: 'drafted', sent: null };
  assert.equal(sandbox.ChemicalMap.covers2020(azOriginal), false);
  assert.equal(sandbox.ChemicalMap.covers2020(az), true);
  assert.equal(sandbox.ChemicalMap.covers2020(ct), false);
  assert.equal(sandbox.ChemicalMap.covers2020({
    program: 'Statewide pesticide records, 2020-present',
    notes: 'Asked in 2026 about 2013-2019'
  }), true);

  const azLine = sandbox.ChemicalMap.newerRecordsLine([az], 'AZ', 'atrazine');
  assert.match(azLine, /Arizona Department of Agriculture/);
  const azOriginalLine = sandbox.ChemicalMap.newerRecordsLine([azOriginal], 'AZ', 'atrazine');
  assert.doesNotMatch(azOriginalLine, /Arizona Department of Agriculture/);
  assert.match(azLine, /^SprayMap has asked these agencies for newer pesticide records: /);
  const azDraftedLine = sandbox.ChemicalMap.newerRecordsLine([azDrafted], 'AZ', 'atrazine');
  assert.doesNotMatch(azDraftedLine, /Arizona Department of Agriculture/);
  assert.equal(azDraftedLine, 'No newer county-level figures are published.');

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

function loadChemicalMap() {
  const src = fs.readFileSync(path.join(root, 'js/chemical-map.js'), 'utf8');
  const sandbox = { window: {}, document: { readyState: 'complete', getElementById: () => null, addEventListener: () => {} } };
  sandbox.window = sandbox;
  vm.runInNewContext(src, sandbox);
  return { src, map: sandbox.ChemicalMap };
}

test('state chemical pages load only their own newer figure file', () => {
  const index = JSON.parse(fs.readFileSync(path.join(root, 'data/state_figures/index.json'), 'utf8'));
  const { src } = loadChemicalMap();
  assert.doesNotMatch(src, /state_pesticide_figures\.json/);
  assert.match(src, /data-state-figures/);
  const figuresOnly = new Set([
    'atrazine/hawaii',
    'glufosinate/vermont',
    'paraquat/hawaii',
    'simazine/hawaii',
    'triclopyr/new-jersey'
  ]);
  for (const file of index.files) {
    const pagePath = path.join(root, 'states', file.state, 'chemicals', file.chemical, 'index.html');
    assert.ok(fs.existsSync(pagePath), `${file.chemical}/${file.state}`);
    const html = fs.readFileSync(pagePath, 'utf8');
    const key = `${file.chemical}/${file.state}`;
    assert.match(html, new RegExp(`data-state-figures="/${file.path}"`));
    assert.match(html, /id="state-figures"/);
    assert.doesNotMatch(html, /state_pesticide_figures\.json/);
    if (figuresOnly.has(key)) {
      assert.match(html, /data-source="state-figures"/);
      assert.match(html, /Figures published by the state/);
      assert.doesNotMatch(html, /USGS farm-use|Latest USGS|county-level estimates/);
      assert.doesNotMatch(html, /<figure class="map">/);
      assert.doesNotMatch(html, /Latest USGS year/);
      const links = JSON.parse(fs.readFileSync(path.join(root, 'data/chemical_links_index.json'), 'utf8'));
      assert.ok(links.pages.some((p) => p.state === file.state_abbr && p.chem === file.chemical && p.figures_only));
    } else {
      assert.match(html, /Newer figures published by the state/);
      assert.match(html, /They are not added to those estimates or to any spray totals/);
      assert.doesNotMatch(html, /These are the newest county-level estimates published/);
      assert.doesNotMatch(html, /No newer county-level figures are published/);
      assert.match(html, /Latest USGS year/);
      assert.match(html, /Newer state-published figures are also on this page/);
    }
  }
  assert.match(fs.readFileSync(path.join(root, 'states/hawaii/index.html'), 'utf8'), /\/states\/hawaii\/chemicals\/atrazine\//);
  assert.match(fs.readFileSync(path.join(root, 'states/vermont/index.html'), 'utf8'), /\/states\/vermont\/chemicals\/glufosinate\//);
  assert.match(fs.readFileSync(path.join(root, 'states/new-jersey/index.html'), 'utf8'), /\/states\/new-jersey\/chemicals\/triclopyr\//);
  const texas = fs.readFileSync(path.join(root, 'states/texas/chemicals/glyphosate/index.html'), 'utf8');
  assert.doesNotMatch(texas, /data-state-figures/);
  assert.doesNotMatch(texas, /id="state-figures"/);
  assert.match(texas, /These are the newest county-level estimates published/);
  const ny = fs.readFileSync(path.join(root, 'states/new-york/chemicals/glyphosate/index.html'), 'utf8');
  assert.match(ny, /The USGS county estimates on this map end in 2019/);
  const generator = fs.readFileSync(path.join(root, 'build/gen_chemical_maps.py'), 'utf8');
  assert.match(generator, /data-state-figures/);
  assert.match(generator, /Latest USGS year/);
  assert.match(generator, /usgs_note_with_state_figures/);
});

test('state figures lead with the newest amount and keep kinds separate', () => {
  const { map } = loadChemicalMap();
  const ny = JSON.parse(fs.readFileSync(path.join(root, 'data/state_figures/glyphosate/new-york.json'), 'utf8'));
  const html = map.stateFiguresHtml(ny, '');
  assert.match(html, /<h3>Sales<\/h3>/);
  assert.match(html, /<h3>Reported use<\/h3>/);
  assert.match(html, /2024 · Statewide:<\/strong> 1,253,543 lb of active ingredient/);
  assert.match(html, /2024 · Statewide:<\/strong> 769,088 lb of active ingredient/);
  assert.match(html, /Earlier years/);
  assert.match(html, /New York State Department of Environmental Conservation annual pesticide report/);
  const salesCaveat = 'Sales to private applicators.';
  assert.equal(html.split(salesCaveat).length - 1, 1);
  assert.doesNotMatch(html, /<\/strong> 0 lb of active ingredient/);
  const reportedLead = html.split('<h3>Reported use</h3>')[1].split('Earlier years')[0];
  assert.doesNotMatch(reportedLead, /leaves out Oswego/);
  assert.match(html, /leaves out Oswego/);
  assert.match(reportedLead, /This statewide total uses the top-ten list/);

  const livingston = map.stateFiguresHtml(ny, 'Livingston');
  assert.match(livingston, /Livingston County/);
  assert.match(livingston, /2021 · Livingston County:<\/strong> 75,266 lb of active ingredient/);
  assert.match(livingston, /Newer figures for this source are published for the whole state only/);
  assert.match(livingston, /2022 · Livingston County:<\/strong> This year's county figure is left out/);
  assert.match(livingston, /newer-notes/);

  const oswego = map.stateFiguresHtml(ny, 'Oswego');
  assert.match(oswego, /This year's figure looks unusually high and is left out until it's confirmed/);
  assert.doesNotMatch(oswego, /Oswego County:<\/strong> 0/);

  const missing = map.stateFiguresHtml(ny, 'NotACounty');
  assert.match(missing, /No published figure for NotACounty\. A missing figure is not zero/);
});

test('statewide-only figures stay labeled statewide when a county is selected', () => {
  const { map } = loadChemicalMap();
  const mn = JSON.parse(fs.readFileSync(path.join(root, 'data/state_figures/glyphosate/minnesota.json'), 'utf8'));
  const html = map.stateFiguresHtml(mn, 'Hennepin');
  assert.match(html, /These figures are published for the whole state only, not by county/);
  assert.match(html, /2025 · Statewide:<\/strong> 17,386,630 lb of active ingredient/);
  assert.doesNotMatch(html, /Hennepin County:<\/strong>/);

  const nj = JSON.parse(fs.readFileSync(path.join(root, 'data/state_figures/glyphosate/new-jersey.json'), 'utf8'));
  const njHtml = map.stateFiguresHtml(nj, '');
  assert.match(njHtml, /<h3>Survey<\/h3>/);
  assert.match(njHtml, /2021 · Statewide:<\/strong> 167,674 lb of active ingredient/);
});

test('note-only entries never display as zero, and mixed units stay separate', () => {
  const { map } = loadChemicalMap();
  const md = JSON.parse(fs.readFileSync(path.join(root, 'data/state_figures/2-4-d/maryland.json'), 'utf8'));
  const html = map.stateFiguresHtml(md, "Prince George's");
  assert.match(html, /This year's figure looks unusually high and is left out until it's confirmed/);
  assert.doesNotMatch(html, /2022 · Prince George's County:<\/strong> 0/);

  const mixed = {
    kinds: {
      reported_use: {
        kind_label: 'Reported use',
        statewide: [
          { year: 2025, amount: 2.65, unit: 'lb', basis: 'active ingredient', source_name: 'Hawaii report', source_url: 'https://example.test/2025', caveats: ['Restricted-use pesticide reports only.'] },
          { year: 2021, amount: 49.42, unit: 'gal', basis: 'product', source_name: 'Hawaii report', source_url: 'https://example.test/2021', caveats: ['Product weight or volume, not active ingredient.'] },
          { year: 2020, note: 'This figure was not published. It is missing, not zero.', unit: 'gal', basis: 'product', source_name: 'Hawaii report', source_url: 'https://example.test/2020', caveats: ['Product weight or volume, not active ingredient.'] }
        ],
        counties: {}
      }
    }
  };
  const mixedHtml = map.stateFiguresHtml(mixed, '');
  assert.match(mixedHtml, /lb of active ingredient/);
  assert.match(mixedHtml, /gal of product/);
  assert.match(mixedHtml, /This figure was not published\. It is missing, not zero/);
  assert.doesNotMatch(mixedHtml, /2020 · Statewide:<\/strong> 0/);
  assert.ok(mixedHtml.indexOf('2025 · Statewide') < mixedHtml.indexOf('gal of product'));
  assert.match(mixedHtml, /2025 · Statewide:<\/strong> 3 lb of active ingredient/);

  const hi = JSON.parse(fs.readFileSync(path.join(root, 'data/state_figures/simazine/hawaii.json'), 'utf8'));
  const hiHtml = map.stateFiguresHtml(hi, 'Hawaii');
  assert.match(hiHtml, /less than 1 gal of product/);
  assert.doesNotMatch(hiHtml, /2021 · Hawaii County:<\/strong> 0/);
  assert.equal(map.fmtAmount(0.24), 'less than 1');
  assert.equal(map.fmtAmount(2.65), '3');
  assert.equal(map.fmtAmount(75265.72), '75,266');
});
