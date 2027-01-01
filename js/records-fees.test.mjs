import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';

const read = p => fs.readFileSync(new URL('../' + p, import.meta.url), 'utf8');
const context = {};
vm.runInNewContext(read('js/records-fees.js'), context);
const F = context.RecordsFees;
const data = JSON.parse(read('data/records_fees.json'));
const tracker = new Map(JSON.parse(read('data/records_requests.json')).requests.map(r => [r.id, r]));
const states = new Set([...read('js/us-states.js').matchAll(/code: '([A-Z]{2})', slug: '([a-z-]+)'/g)].map(m => m[1]));

test('quoted fees match tracked requests and have an amount, date and source', () => {
  assert.equal(new Set(data.quotes.map(q => q.request_id)).size, data.quotes.length);
  for (const q of data.quotes) {
    const row = tracker.get(q.request_id);
    assert.ok(row, q.request_id);
    for (const k of ['agency', 'state', 'amount', 'quote_date']) assert.ok(q[k], q.request_id + ' ' + k);
    assert.match(q.amount, /\$\d/);
    assert.match(q.quote_date, /^\d{4}-\d{2}-\d{2}$/);
    assert.equal(new Date(q.quote_date + 'T00:00:00Z').toISOString().slice(0, 10), q.quote_date);
    assert.ok(Array.isArray(q.source) && q.source.length, q.request_id);
    for (const s of q.source) {
      if (s.startsWith('data/')) assert.ok(fs.existsSync(new URL('../' + s, import.meta.url)), s);
      else assert.match(s, /^agency email dated \d{4}-\d{2}-\d{2}$/);
    }
    for (const s of [q.state, ...(q.also_states || [])]) assert.ok(states.has(s), q.request_id + ' ' + s);
    assert.notEqual(row.status, 'drafted', q.request_id);
  }
});

test('fee entries contain no contact details or accusatory wording', () => {
  assert.doesNotMatch(JSON.stringify(data), /@|https?:|\d{3}[-.) ]+\d{3}[-. ]\d{4}|P\.?\s?O\.? Box/i);
  assert.doesNotMatch(JSON.stringify(data), /refus|stonewall|hiding|hidden|withh(?:o|e)ld/i);
});

test('each state shows only its own quoted fees in the requested wording', () => {
  const ks = F.html(data, 'KS');
  assert.match(ks, /Records quoted with a fee/);
  assert.match(ks, /<b>City of Lenexa<\/b> quoted \$192 to provide these records \(quote dated 2026-12-31\)\. Request CITY-611-2026\./);
  assert.match(ks, /\$100 deposit/);
  assert.match(ks, /narrow this request to county glyphosate sales totals/);
  assert.doesNotMatch(ks, /Sheridan/);
  assert.match(F.html(data, 'WY'), /Sheridan County Weed &amp; Pest Control District<\/b> quoted \$2,365/);
  assert.match(F.html(data, 'CA'), /Tahoe Regional Planning Agency<\/b> quoted a \$466 deposit/);
  assert.match(F.html(data, 'NV'), /Tahoe Regional Planning Agency/);
  assert.equal(F.html(data, 'ZZ'), '');
  for (const code of states) {
    for (const q of F.forState(data, code)) assert.ok(q.state === code || (q.also_states || []).includes(code));
  }
});

test('rendering escapes text and skips incomplete entries', () => {
  const q = { agency: '<img src=x>', state: 'KS', amount: '$1', quote_date: '2026-12-31', notes: ['<script>'] };
  const h = F.html({ quotes: [q, { ...q, agency: 'Missing date', quote_date: '' }, { ...q, agency: 'Missing amount', amount: '' }] }, 'KS');
  assert.doesNotMatch(h, /<img|<script|Missing date|Missing amount/);
  assert.match(h, /&lt;img/);
});

test('California and the shared state app load the fee list with records requests', () => {
  assert.match(read('index.html'), /function renderRecordsRequests\(\)\{\s*showCaliforniaRecordsFees\(\);/);
  assert.match(read('js/state-app.js'), /function loadRequests\(\) \{\s*showRecordsFees\(\);/);
  for (const p of ['index.html', 'js/state-app.js']) assert.match(read(p), /\/js\/records-fees\.js/);
});
