import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';

const read = p => fs.readFileSync(new URL(p, import.meta.url), 'utf8');
const context = {};
vm.createContext(context);
vm.runInContext(read('./farm-use.js'), context);
const F = context.FarmUse;
const d = JSON.parse(read('../data/farm_use_estimates.json'));
const PRODUCTS = ['paraquat', 'atrazine', 'dicamba', '2,4-D'];

test('covers the lower 48 except California, which has its own use reports', () => {
  assert.equal(Object.keys(d.states).length, 47);
  for (const s of ['AK', 'HI', 'CA']) assert.ok(!d.states[s], s);
  for (const [s, v] of Object.entries(d.states)) assert.deepEqual(Object.keys(v).sort(), [...PRODUCTS].sort(), s);
});

test('paraquat has no 2019 figure anywhere, and the page says no data instead of zero', () => {
  for (const [s, v] of Object.entries(d.states)) assert.ok(!('2019' in v.paraquat), s);
  assert.equal(F.range(undefined), 'no data');
  const card = F.html(d, 'WA', 'Washington').split('<div class="fucard">')[1];
  assert.match(card, /2019\*<\/th><td>no data/);
  assert.match(card, /2013–2018/);
});

test('figures match the ones SprayMap publishes for Washington, the Texas coast and Illinois', () => {
  const wa = d.states.WA.paraquat;
  assert.equal(F.range(wa[2013]), '121,000 to 157,000');
  assert.equal(F.range(wa[2017]), '355,000 to 545,000');
  assert.equal(F.range(wa[2018]), '461,000 to 530,000');
  const tx = d.groups.find(g => g.state === 'TX');
  assert.equal(tx.product, 'atrazine');
  assert.equal(F.range(tx.years[2016]), '821,000');
  assert.equal(F.range(tx.years[2017]), '426,000 to 460,000');
  assert.equal(F.range(d.states.IL.dicamba[2016]), '165,000 to 241,000');
  assert.equal(F.range(d.states.IL['2,4-D'][2017]), '2,376,000 to 2,412,000');
});

test('says what it is, stars the preliminary years, and shows the coastal group only for Texas', () => {
  const tx = F.html(d, 'TX', 'Texas');
  assert.match(tx, /Federal estimates, not spray records/);
  assert.match(tx, /2018\*/);
  assert.match(tx, /10 counties from Corpus Christi to Galveston/);
  assert.match(tx, /All of Texas/);
  assert.doesNotMatch(F.html(d, 'IL', 'Illinois'), /Gulf Coast/);
  assert.equal(F.html(d, 'AK', 'Alaska'), '');
});

test('every page that asks for estimates loads the script and has data, and no covered state is left out', () => {
  const seen = new Set();
  for (const slug of fs.readdirSync(new URL('../states/', import.meta.url))) {
    const p = new URL('../states/' + slug + '/index.html', import.meta.url);
    if (!fs.existsSync(p)) continue;
    const page = fs.readFileSync(p, 'utf8');
    const m = page.match(/data-farm-use="([A-Z]{2})"/);
    if (!m) continue;
    assert.match(page, /src="\/js\/farm-use\.js"/, slug);
    assert.ok(d.states[m[1]], slug);
    seen.add(m[1]);
  }
  assert.deepEqual([...seen].sort(), Object.keys(d.states).sort());
});
