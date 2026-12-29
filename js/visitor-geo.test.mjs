import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';

const context = {};
vm.createContext(context);
vm.runInContext(fs.readFileSync(new URL('./visitor-geo.js', import.meta.url), 'utf8'), context);
const Geo = context.SprayGeo;

const INSIDE = {
  'San Francisco': [37.7749, -122.4194],
  'Los Angeles': [34.0522, -118.2437],
  'San Diego': [32.7157, -117.1611],
  Quincy: [39.9336, -120.947],
  Alturas: [41.4871, -120.5425],
  Eureka: [40.8021, -124.1637],
  'South Lake Tahoe': [38.9399, -119.9772],
  Bishop: [37.3635, -118.3951],
  'El Centro': [32.792, -115.563],
  Blythe: [33.6103, -114.5964],
  Needles: [34.8481, -114.6141],
  Truckee: [39.328, -120.1833],
};

const OUTSIDE = {
  Reno: [39.5296, -119.8138],
  'Incline Village': [39.251, -119.953],
  'Las Vegas': [36.1699, -115.1398],
  Phoenix: [33.4484, -112.074],
  Portland: [45.5152, -122.6784],
  Tijuana: [32.5149, -117.0382],
  Gardnerville: [38.9413, -119.7496],
  'ocean west of the coast': [37.5, -125.2],
};

test('California cities fall inside the state boundary', () => {
  for (const name of Object.keys(INSIDE)) {
    const pair = INSIDE[name];
    assert.equal(Geo.inCaliforniaBounds(pair[0], pair[1]), true, name);
  }
});

test('places outside California fall outside the state boundary', () => {
  for (const name of Object.keys(OUTSIDE)) {
    const pair = OUTSIDE[name];
    assert.equal(Geo.inCaliforniaBounds(pair[0], pair[1]), false, name);
  }
});

test('IP auto-center requires US, CA, and a point inside the state', () => {
  assert.equal(Geo.ipLooksLikeCalifornia({
    lat: 37.77, lon: -122.42, country: 'US', region: 'CA',
  }), true);
  assert.equal(Geo.ipLooksLikeCalifornia({
    lat: 37.77, lon: -122.42, country: 'us', region: 'ca',
  }), true);
  assert.equal(Geo.ipLooksLikeCalifornia({
    lat: 39.53, lon: -119.81, country: 'US', region: 'NV',
  }), false);
  assert.equal(Geo.ipLooksLikeCalifornia({
    lat: 39.53, lon: -119.81, country: 'US', region: 'CA',
  }), false);
  assert.equal(Geo.ipLooksLikeCalifornia({
    lat: 37.77, lon: -122.42, country: 'MX', region: 'CA',
  }), false);
  assert.equal(Geo.ipLooksLikeCalifornia({
    lat: 37.77, lon: -122.42, country: 'US', region: '',
  }), false);
  assert.equal(Geo.ipLooksLikeCalifornia(null), false);
  assert.equal(Geo.ipLooksLikeCalifornia({ country: 'US', region: 'CA' }), false);
});

test('only a county, region, place, coordinate, or embed link blocks auto-center', () => {
  assert.equal(Geo.explicitMapLink({}), false);
  assert.equal(Geo.explicitMapLink(null), false);
  assert.equal(Geo.explicitMapLink({ method: 'aerial', tab: 'map', donate: true }), false);
  assert.equal(Geo.explicitMapLink({ county: 'Plumas' }), true);
  assert.equal(Geo.explicitMapLink({ region: 'northern-sierra' }), true);
  assert.equal(Geo.explicitMapLink({ place: 'lake-tahoe' }), true);
  assert.equal(Geo.explicitMapLink({ view: { lat: 40.05, lng: -120.95, z: 12 } }), true);
  assert.equal(Geo.explicitMapLink({ embed: true }), true);
  assert.equal(Geo.explicitMapLink({ layer: 'water-tests' }), true);
  assert.equal(Geo.explicitMapLink({ layer: 'planned-use' }), true);
  assert.equal(Geo.explicitMapLink({ layer: 'caltrans' }), true);
  assert.equal(Geo.explicitMapLink({ layer: 'ceden' }), false);
  assert.equal(Geo.explicitMapLink({ tab: 'map' }), false);
  assert.equal(Geo.explicitMapLink({ view: { lat: 'nope', lng: 1 } }), false);
});

test('the local view is a neighborhood zoom, not the statewide zoom', () => {
  assert.equal(Geo.VISITOR_ZOOM, 11);
  assert.ok(Geo.GEO_TIMEOUT_MS >= 1000 && Geo.GEO_TIMEOUT_MS <= 4000);
});

test('the page wires the script, the button, and the 2020–2025 statewide note', () => {
  const html = fs.readFileSync(new URL('../index.html', import.meta.url), 'utf8');
  assert.match(html, /src="js\/visitor-geo\.js"/);
  assert.match(html, /setAttribute\('aria-label','Locate me'\)/);
  assert.match(html, /Statewide Pesticide Use Reports 2020\\u20132025, Plumas County reports through 2026, and USFS records\./);
  assert.equal(html.includes('2020\\u20132023 (2024 for the Northern Sierra)'), false);
  const calls = html.match(/\.getCurrentPosition\s*\(/g) || [];
  assert.equal(calls.length, 1);
});
