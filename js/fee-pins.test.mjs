import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';

const read = p => fs.readFileSync(new URL(p, import.meta.url), 'utf8');
const context = {};
vm.createContext(context);
vm.runInContext(read('./fee-pins.js'), context);
const Fee = context.FeePins;
const data = JSON.parse(read('../data/fee_requests.json'));
const tracker = JSON.parse(read('../data/records_requests.json')).requests;
const byId = new Map(tracker.map(r => [r.id, r]));

test('every pin matches a request in the tracker that still has no records on the site', () => {
  for (const a of data.agencies) {
    const row = byId.get(a.request_id);
    assert.ok(row, a.request_id + ' is not in data/records_requests.json');
    assert.equal(row.sent, a.requested, a.request_id + ' requested date');
    assert.ok(!['ingested', 'published', 'drafted'].includes(row.status), a.request_id + ' is ' + row.status + ': remove the pin');
    assert.ok(a.quoted >= a.requested, a.request_id + ' quoted before it was asked');
  }
  assert.equal(new Set(data.agencies.map(a => a.request_id)).size, data.agencies.length, 'one pin per request');
});

test('pins are complete, in the United States, and name no person or contact', () => {
  for (const a of data.agencies) {
    for (const k of ['agency', 'state', 'city', 'figure', 'records', 'note', 'requested', 'quoted']) assert.ok(a[k], a.request_id + ' ' + k);
    assert.match(a.state, /^[A-Z]{2}$/);
    assert.ok(a.lat > 18 && a.lat < 72 && a.lon < -65 && a.lon > -180, a.request_id + ' coordinates');
    assert.match(a.note, /aren't on the map\.$/, a.request_id + ' note says why there is no data');
    assert.doesNotMatch(JSON.stringify(a), /@|https?:|\d{3}[-.) ]+\d{3}[-. ]\d{4}|P\.?\s?O\.? Box/i, a.request_id);
  }
});

test('popup carries the fee, the dates and the not-a-spray-site line', () => {
  const html = Fee.popupHtml(data.agencies.find(a => a.request_id === 'nd-bismarck-parks-district-herbicide'));
  assert.match(html, /Asked for a fee: \$125/);
  assert.match(html, /Records requested December 2026: park spray records\./);
  assert.match(html, /December 21, 2026/);
  assert.match(html, /not a spray site/);
});

test('state filter and escaping', () => {
  assert.equal(Fee.forState(data, 'all').length, data.agencies.length);
  assert.ok(Fee.forState(data, 'OR').every(a => a.state === 'OR'));
  assert.equal(Fee.forState(data, 'ZZ').length, 0);
  assert.doesNotMatch(Fee.popupHtml({ agency: '<img>', city: 'x', state: 'CA', figure: '$1', records: 'r', note: 'n', requested: '2026-12-01', quoted: '2026-12-02' }), /<img>/);
});

test('every state page carries the fee block and script', () => {
  const dir = new URL('../states/', import.meta.url);
  for (const s of fs.readdirSync(dir, { withFileTypes: true }).filter(d => d.isDirectory() && d.name !== 'maps')) {
    const html = fs.readFileSync(new URL(s.name + '/index.html', dir), 'utf8');
    assert.match(html, /\/js\/fee-pins\.js/, s.name);
    if (s.name !== 'oregon') assert.match(html, /data-fee-pins="[A-Z]{2}"/, s.name);
  }
});
