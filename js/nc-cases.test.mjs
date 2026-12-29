import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';

const read = p => fs.readFileSync(new URL(p, import.meta.url), 'utf8');
const context = {};
vm.createContext(context);
vm.runInContext(read('./nc-cases.js'), context);
const Nc = context.NcCases;
const d = JSON.parse(read('../data/nc/pesticide_cases.json'));

test('statewide totals match the closed-case file', () => {
  assert.equal(d.totals.total_cases, 1079);
  assert.equal(d.totals.investigations, 437);
  assert.equal(d.totals.citizen_inquiries, 642);
  assert.equal(d.totals.investigations + d.totals.citizen_inquiries, d.totals.total_cases);
  const html = Nc.html(d);
  assert.match(html, /1,079/);
  assert.match(html, /437/);
  assert.match(html, /642/);
  assert.match(html, /411/);
  assert.match(html, /151/);
  assert.match(html, /\$203,704/);
});

test('calls them cases, and says a case does not necessarily mean a violation', () => {
  const html = Nc.html(d);
  assert.match(html, /closed NCDA&amp;CS cases from 2019–2026/);
  assert.match(html, /437 are investigations and 642 are citizen inquiries/);
  assert.match(html, /A case doesn't necessarily mean a violation was found/);
  assert.match(html, /not counted as applications/);
  assert.doesNotMatch(html, /not confirmed misuse|confirmed misuse/i);
  assert.doesNotMatch(html, /misuse cases|pesticide misuse|investigations of misuse/i);
  assert.doesNotMatch(html, /not confirmed misuse and not applications/);
});

test('county table keeps Multiple counties and County not reported at the bottom', () => {
  const rows = Nc.countyRows(d);
  assert.equal(rows.length, 99);
  assert.equal(rows[rows.length - 2].county, 'Multiple counties');
  assert.equal(rows[rows.length - 1].county, 'County not reported');
  assert.ok(rows.slice(0, -2).every(r => r.bucket_type === 'county'));
  const html = Nc.html(d);
  const multi = html.lastIndexOf('Multiple counties');
  const none = html.lastIndexOf('County not reported');
  const yancey = html.lastIndexOf('>Yancey<');
  assert.ok(yancey > 0 && multi > yancey && none > multi);
  assert.match(html, /Clay, Martin, Swain have no cases/);
});

test('only the North Carolina state page loads the cases table', () => {
  const nc = read('../states/north-carolina/index.html');
  assert.match(nc, /data-nc-cases/);
  assert.match(nc, /src="\/js\/nc-cases\.js"/);
  for (const slug of fs.readdirSync(new URL('../states/', import.meta.url))) {
    if (slug === 'north-carolina' || slug === 'maps' || slug === 'index.html') continue;
    const p = new URL('../states/' + slug + '/index.html', import.meta.url);
    if (!fs.existsSync(p)) continue;
    const page = fs.readFileSync(p, 'utf8');
    assert.doesNotMatch(page, /nc-cases/, slug);
  }
});
