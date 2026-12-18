import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';

const src = fs.readFileSync(new URL('./geo.js', import.meta.url), 'utf8');
const mod = await import('data:text/javascript;base64,' + Buffer.from(src).toString('base64'));

function call(headers, method) {
  const request = new Request('https://spraymapca.org/api/geo', {
    method: method || 'GET',
    headers: headers || {},
  });
  return mod.default(request);
}

test('returns Vercel geolocation headers as JSON and never caches them', async () => {
  const res = await call({
    'x-vercel-ip-latitude': '39.9336',
    'x-vercel-ip-longitude': '-120.9470',
    'x-vercel-ip-country': 'us',
    'x-vercel-ip-country-region': 'ca',
    'x-vercel-ip-city': 'Quincy',
    'x-forwarded-for': '203.0.113.9',
    'x-real-ip': '203.0.113.9',
  });
  assert.equal(res.status, 200);
  assert.equal(res.headers.get('cache-control'), 'no-store, private');
  assert.match(res.headers.get('content-type'), /^application\/json/);
  const body = await res.json();
  assert.deepEqual(body, {
    lat: 39.9336,
    lon: -120.947,
    country: 'US',
    region: 'CA',
    city: 'Quincy',
  });
  assert.equal(JSON.stringify(body).includes('203.0.113.9'), false);
});

test('decodes a percent-encoded city and ignores blank coordinates', async () => {
  const res = await call({
    'x-vercel-ip-latitude': '  ',
    'x-vercel-ip-longitude': 'nope',
    'x-vercel-ip-city': 'San%20Francisco',
  });
  const body = await res.json();
  assert.equal(body.lat, null);
  assert.equal(body.lon, null);
  assert.equal(body.country, null);
  assert.equal(body.region, null);
  assert.equal(body.city, 'San Francisco');
});

test('empty headers are a 200 with nulls so the map can fall back', async () => {
  const res = await call();
  assert.equal(res.status, 200);
  assert.equal(res.headers.get('cache-control'), 'no-store, private');
  assert.deepEqual(await res.json(), {
    lat: null, lon: null, country: null, region: null, city: null,
  });
});

test('HEAD carries the same private cache header and no body', async () => {
  const res = await call({ 'x-vercel-ip-country': 'US' }, 'HEAD');
  assert.equal(res.status, 200);
  assert.equal(res.headers.get('cache-control'), 'no-store, private');
  assert.equal(await res.text(), '');
});

test('other methods are rejected and still uncached', async () => {
  const res = await call({}, 'POST');
  assert.equal(res.status, 405);
  assert.equal(res.headers.get('cache-control'), 'no-store, private');
  assert.deepEqual(await res.json(), { error: 'GET only' });
});

test('a broken city escape is returned as-is instead of failing the request', () => {
  const body = mod.geoPayload(function (name) {
    return name === 'x-vercel-ip-city' ? '%' : '';
  });
  assert.equal(body.city, '%');
  assert.equal(body.lat, null);
});

test('the handler source does not read the visitor IP', () => {
  assert.equal(/x-forwarded-for|x-real-ip|remoteAddress/i.test(src), false);
});
