import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';

const html = fs.readFileSync(new URL('../index.html', import.meta.url), 'utf8');
const sciStart = html.indexOf('id="sciview"');
const workStart = html.indexOf('id="workview"');
const rawStart = html.indexOf('id="rawview"');
assert.ok(sciStart > 0 && workStart > sciStart && rawStart > workStart);
const sci = html.slice(sciStart, workStart);
const work = html.slice(workStart, rawStart);

test('Science tab has an alternatives section with grazing and three city policies', () => {
  assert.match(sci, /id="alternatives"/);
  assert.match(sci, /id="grazing"/);
  assert.match(sci, /id="cityPolicies"/);
  assert.match(sci, /Targeted grazing: brush/);
  assert.match(sci, /What it is/);
  assert.match(sci, /Where it fits/);
  assert.match(sci, /The honest trade-offs/);
  assert.match(sci, /City of Arcata: Pesticide Reduction Plan \(approved by the City Council on November 17, 2004\)/);
  assert.match(sci, /City of Santa Rosa: City-wide Integrated Pest Management Policy 000-74 \(effective March 5, 2024\)/);
  assert.match(sci, /City of Martinez: Integrated Pest Management \(IPM\) Policy \(April 2015\)/);
  assert.match(sci, /written policies, not necessarily what was done in practice/);
  assert.match(sci, /Director of Environmental Services/);
  assert.match(sci, /Fire Marshal or Police Chief/);
  assert.match(sci, /names no banned product and sets no numeric reduction target/);
  assert.equal(sci.includes('Atlanta'), false);
  assert.equal(sci.includes('August&nbsp;8'), false);
  assert.equal(sci.includes('Rich Bar'), false);
  assert.equal(sci.includes('Working Forest'), false);
});

test('the grazing id lives on the Science tab, not the hidden Working Forests copy', () => {
  assert.equal((html.match(/id="grazing"/g) || []).length, 1);
  assert.equal(work.includes('id="grazing"'), false);
  assert.match(work, /Targeted grazing: brush/);
});

test('a Science deep link can scroll to a hash target after the tab opens', () => {
  assert.match(html, /function openSciHash\(/);
  assert.match(html, /collapsifyCards\(document\.getElementById\('sciview'\)\); openSciHash\(\);/);
  assert.match(html, /hashchange/);
});
