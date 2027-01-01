import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
import { execFileSync } from 'node:child_process';

const read = (p) => fs.readFileSync(new URL('../' + p, import.meta.url), 'utf8');
const ctx = {};
vm.runInNewContext(read('js/state-app.js'), ctx);
const A = ctx.StateApp;
const plain = (x) => JSON.parse(JSON.stringify(x));

/* Two square counties side by side, x from 0 to 2. */
const geo = () => ({ counties: [
  { f: '39001', n: 'West', p: [[[[0, 0], [1, 0], [1, 1], [0, 1], [0, 0]]]] },
  { f: '39003', n: 'East', p: [[[[1, 0], [2, 0], [2, 1], [1, 1], [1, 0]]]] }
] });
/* One filing covers a place in each county; one treatment; one permit; one dot outside the state. */
const doc = () => ({ v: 1, fine: 3, built: '2026-12-30T00:00:00Z',
  la: [50000, 50000, 20000, 500000], lo: [50000, 150000, 150000, 50000], products: ['Glyphosate'], operators: [],
  sources: [{ key: 'filings', label: 'F', kind: 'planned', filings: 1 }, { key: 'spray', label: 'S', kind: 'treated' }, { key: 'permits', label: 'P', kind: 'permit' }],
  r: { c: [0, 1, 1, 2, 3], s: [0, 0, 1, 2, 1], y: [2024, 2024, 2025, 0, 2025], k: ['herbicide', 'herbicide', 'insecticide', 'unknown', 'herbicide'], d: ['p', 'p', 't', 'p', 't'],
    p: [0, 0, -1, -1, -1], o: [-1, -1, -1, -1, -1], m: [1, 1, 2, 0, 0], n: [1, 0, 4, 1, 9], a: [1, 1, 4, 1, 9], ac: [10, 10, 5, 0, 1] } });
const all = { county: null, year: null, method: null, src: null };

test('a filing over two places counts once for the state and once in each county', () => {
  const D = A.decode(doc(), geo(), 0.05);
  assert.equal(A.totals(D, all).n, 6);
  assert.equal(A.totals(D, { ...all, county: 0 }).n, 1);
  assert.equal(A.totals(D, { ...all, county: 1 }).n, 6);
});

test('dots outside the state are left out of the map and every total', () => {
  const D = A.decode(doc(), geo(), 0.05);
  assert.equal(D.outside, 1);
  assert.equal(D.outsideRows, 9);
  assert.equal(A.scopedCells(D, all).length, 3);
});

test('permits stay apart from plans, and only treatments add acres', () => {
  const D = A.decode(doc(), geo(), 0.05), T = A.totals(D, all);
  assert.deepEqual(plain(T.kind), { p: 1, t: 4, e: 1 });
  assert.equal(T.acres, 5);
  assert.deepEqual(plain(A.scopedCells(D, all).map((c) => c.t)), [0, 4, 0]);
});

test('a dot is coloured by its reported treatments first', () => {
  const D = A.decode(doc(), geo(), 0.05);
  assert.equal(A.scopedCells(D, all)[1].top, 'insecticide');
});

test('one mix written in two orders is one product', () => {
  const d = doc(); d.products = ['Picloram, 2,4-D', 'Glyphosate', '2,4-D, PICLORAM']; d.r.p = [0, 1, 2, -1, -1];
  const D = A.decode(d, geo(), 0.05), T = A.totals(D, { ...all, county: 1 });
  assert.deepEqual(plain(D.doc.products), ['2,4-D, Picloram', 'Glyphosate']);
  assert.equal(T.prod[0], 4);
});

test('year and method filters follow the record', () => {
  const D = A.decode(doc(), geo(), 0.05);
  assert.equal(A.totals(D, { ...all, year: 2025 }).n, 4);
  assert.equal(A.totals(D, { ...all, method: 'aerial' }).n, 1);
});

test('a dot asks for the same grid square the database uses, west of Greenwich too', () => {
  const D = A.decode({ ...doc(), la: [3995012, 0, 0, 3995500], lo: [-8299999, 0, 0, -8300500] }, { counties: [] }, 0.05);
  assert.deepEqual(plain(A.cellKey(D, 0)), { lat: 39950, lon: -83000, coarse: false });
  assert.deepEqual(plain(A.cellKey(D, 3)), { lat: 3995, lon: -8301, coarse: true });
});

test('a point just off the shore joins the nearest county', () => {
  const g = A.boxCounties(geo().counties);
  assert.equal(A.countyAt(g, 2.02, 0.5, 0.05), 1);
  assert.equal(A.countyAt(g, 2.2, 0.5, 0.05), -1);
});

test('county words follow the state', () => {
  assert.equal(A.countyName({ f: '39001', n: 'Adams' }, 'OH'), 'Adams County');
  assert.equal(A.countyName({ f: '22001', n: 'Acadia' }, 'LA'), 'Acadia Parish');
  assert.equal(A.countyName({ f: '51600', n: 'Fairfax (city)' }, 'VA'), 'Fairfax (city)');
});

test('records requests find their state', () => {
  const names = { oregon: 'OR', nevada: 'NV', ohio: 'OH' };
  assert.equal(A.requestState({ county: 'Oregon (Statewide)' }, names), 'OR');
  assert.equal(A.requestState({ county: 'Washoe County, Nevada' }, names), 'NV');
  assert.equal(A.requestState({ county: 'Franklin, OH' }, names), 'OH');
  assert.equal(A.requestState({ county: '', agency: 'Ohio Department of Transportation (OH)' }, names), 'OH');
  assert.equal(A.requestState({ county: '', id: 'oh-delaware-county' }, names), 'OH');
  assert.equal(A.requestState({ county: 'Butte', id: 'butte-county-ag' }, names), '');
});

test('base=topo chooses Topographic and a missing base keeps Satellite', () => {
  assert.equal(A.parseBase('topo'), 'topo');
  assert.equal(A.parseBase('Topographic'), 'topo');
  assert.equal(A.parseBase('streets'), 'streets');
  assert.equal(A.parseBase('sat'), 'sat');
  assert.equal(A.parseBase(''), '');
  assert.equal(A.parseBase(null), '');
  assert.equal(A.parseBase('nope'), '');
  const app = read('js/state-app.js');
  assert.match(app, /currentBase = askedBase \|\| 'sat'/);
  assert.match(app, /if \(onMap && currentBase && currentBase !== 'sat'\) p\.push\('base=' \+ currentBase\)/);
});

test('downloads cannot run spreadsheet formulas', () => {
  assert.equal(A.csvCell('=1+1'), "'=1+1");
  assert.equal(A.csvCell('-83.1'), '-83.1');
  assert.equal(A.csvCell('a "b", c'), '"a ""b"", c"');
});

test('shared copies and state pages are up to date', () => {
  const out = execFileSync('python3', ['build/gen_state_app.py', '--check'], { cwd: new URL('..', import.meta.url), encoding: 'utf8' });
  assert.match(out, /up to date/);
});

test('every state has its page, outline and towns', () => {
  const states = {};
  vm.runInNewContext(read('js/us-states.js'), states);
  const list = states.SprayStates.STATES.filter((s) => s.code !== 'CA');
  assert.equal(list.length, 49);
  list.forEach((s) => {
    const page = read('states/' + s.slug + '/index.html');
    assert.ok(page.includes('<script src="/js/state-app.js" data-state="' + s.code + '"></script>'), s.code);
    assert.ok(page.indexOf('/js/us-states.js') < page.indexOf('/js/state-app.js'), s.code);
    const g = JSON.parse(read('data/us/counties/' + s.code.toLowerCase() + '.json'));
    assert.ok(g.counties.length && g.outline.length, s.code);
    assert.ok(JSON.parse(read('data/us/towns/' + s.code.toLowerCase() + '.json')).towns.length, s.code);
  });
});

test('the daily refresh covers exactly the states that have a page', async () => {
  const { STATES } = await import('../scripts/refresh_state_pages.mjs');
  const files = fs.readdirSync(new URL('../data/us/counties/', import.meta.url)).map((f) => f.replace('.json', '').toUpperCase()).filter((c) => c !== 'CA').sort();
  assert.deepEqual([...STATES].sort(), files);
});

test('when the records are switched off, the plain page comes back with everything the tabs borrowed', () => {
  const s = read('js/state-app.js');
  assert.match(s, /e\.message === 'closed'\) \{ plain\(\); return; \}/);
  assert.match(s, /spots\.forEach\(function \(x\) \{ if \(x\[1\]\.parentNode\) x\[1\]\.parentNode\.replaceChild\(x\[0\], x\[1\]\); \}\)/);
  assert.match(read('css/state-app.css'), /html\.sa #stateApp \.card\{color:#222/);
});
