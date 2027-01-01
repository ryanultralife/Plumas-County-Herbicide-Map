import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.dirname(fileURLToPath(import.meta.url));
const context = {};
vm.createContext(context);
vm.runInContext(fs.readFileSync(new URL('./us-states.js', import.meta.url), 'utf8'), context);
const States = context.SprayStates;

test('catalog lists all 50 states with unique codes and slugs', () => {
  assert.equal(States.STATES.length, 50);
  const codes = new Set(States.STATES.map((s) => s.code));
  const slugs = new Set(States.STATES.map((s) => s.slug));
  assert.equal(codes.size, 50);
  assert.equal(slugs.size, 50);
  assert.equal(States.resolve('ca').name, 'California');
  assert.equal(States.resolve('TX').slug, 'texas');
  assert.equal(States.resolve('new york').code, 'NY');
  assert.equal(States.hrefFor('CA'), '/?state=ca');
  assert.equal(States.hrefFor('colorado'), '/states/colorado/');
});

test('every non-California state page exists', () => {
  for (const state of States.STATES) {
    if (state.code === 'CA') continue;
    const file = path.join(root, '..', 'states', state.slug, 'index.html');
    assert.equal(fs.existsSync(file), true, state.slug);
    const html = fs.readFileSync(file, 'utf8');
    assert.match(html, /js\/state-switcher\.js/);
    assert.match(html, /data-state-switcher/);
    assert.match(html, /href="\/\?state=ca"/);
  }
});

test('preference helpers read cookies and remember an explicit choice', () => {
  assert.equal(States.parseCookie('a=1; spraymap_state=tx; b=2', 'spraymap_state'), 'tx');
  const store = {
    data: {},
    getItem(k) { return this.data[k] || null; },
    setItem(k, v) { this.data[k] = v; },
  };
  const doc = { cookie: '' };
  States.writePreference('California', doc, store, { protocol: 'https:' });
  assert.match(doc.cookie, /spraymap_state=ca/);
  assert.equal(store.data.spraymap_state, 'ca');
  assert.equal(States.readPreference({ cookie: 'spraymap_state=ny' }, store).code, 'NY');
});

test('bare home and California deep links are distinguished', () => {
  assert.equal(States.isBareHome(''), true);
  assert.equal(States.isBareHome('?state=ca'), true);
  assert.equal(States.isBareHome('?tab=map'), false);
  assert.equal(States.hasCaliforniaDeepLink('?county=Plumas'), true);
  assert.equal(States.hasCaliforniaDeepLink('?base=topo'), true);
  assert.equal(States.hasCaliforniaDeepLink('?state=tx'), false);
  assert.equal(States.currentFromPath('/').code, 'CA');
  assert.equal(States.currentFromPath('/states/texas/').code, 'TX');
});

test('the live map and gallery wire the 50-state switcher', () => {
  const home = fs.readFileSync(path.join(root, '..', 'index.html'), 'utf8');
  const gallery = fs.readFileSync(path.join(root, '..', 'states', 'index.html'), 'utf8');
  assert.match(home, /src="js\/us-states\.js"/);
  assert.match(home, /src="js\/state-switcher\.js"/);
  assert.match(home, /id="bstates"/);
  assert.match(home, /All 50 states/);
  assert.match(gallery, /href="\/\?state=ca"/);
  assert.match(gallery, /id="statesGallerySearch"/);
  assert.match(gallery, /<strong>California<\/strong>/);
  assert.match(gallery, /js\/state-switcher\.js/);
});
