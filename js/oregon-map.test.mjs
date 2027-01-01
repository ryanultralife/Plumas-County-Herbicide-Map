import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.dirname(fileURLToPath(import.meta.url));
const context = {};
vm.createContext(context);
vm.runInContext(fs.readFileSync(new URL('./oregon-map.js', import.meta.url), 'utf8'), context);
const Map = context.OregonMap;

test('query parser applies Oregon defaults and safe fallbacks', () => {
  const blank = Map.parseQuery('');
  assert.equal(blank.embed, false);
  assert.equal(blank.layer, 'all');
  assert.equal(blank.region, '');
  assert.equal(blank.base, '');
  assert.equal(blank.view.lat, 44.0);
  assert.equal(blank.view.lon, -120.5);
  assert.equal(blank.view.z, 7);

  const coast = Map.parseQuery('?region=coast-range&layer=aerial&embed=1');
  assert.equal(coast.embed, true);
  assert.equal(coast.layer, 'aerial');
  assert.equal(coast.region, 'coast-range');
  assert.equal(coast.base, '');

  const topo = Map.parseQuery('?region=coast-range&embed=1&base=topo');
  assert.equal(topo.embed, true);
  assert.equal(topo.region, 'coast-range');
  assert.equal(topo.base, 'topo');
  assert.equal(Map.parseBase('Topographic'), 'topo');
  assert.equal(Map.parseBase('streets'), 'streets');
  assert.equal(Map.parseBase('satellite'), 'sat');
  assert.equal(Map.parseBase('nope'), '');
  assert.equal(coast.view.lat, 44.35);
  assert.equal(coast.view.lon, -123.65);
  assert.equal(coast.view.z, 8);

  const bad = Map.parseQuery('?region=portland&layer=glyphosate&embed=yes&ll=nope&z=99');
  assert.equal(bad.embed, false);
  assert.equal(bad.layer, 'all');
  assert.equal(bad.region, '');
  assert.equal(bad.ll, null);
  assert.equal(bad.view.lat, 44.0);
  assert.equal(bad.view.lon, -120.5);
  assert.equal(bad.view.z, 7);
});

test('explicit ll and z override the region preset', () => {
  const parsed = Map.parseQuery('?region=coast-range&ll=45.5,-122.6&z=11');
  assert.equal(parsed.region, 'coast-range');
  assert.equal(parsed.ll.lat, 45.5);
  assert.equal(parsed.ll.lon, -122.6);
  assert.equal(parsed.view.lat, 45.5);
  assert.equal(parsed.view.lon, -122.6);
  assert.equal(parsed.view.z, 11);

  const badZoom = Map.parseQuery('?ll=44.1,-123.1&z=1');
  assert.equal(badZoom.view.z, 7);
});

test('layer filters keep aerial FERNS cells distinct from other sources', () => {
  const ferns = { src: 'ODF FERNS', n: 10, aerial_n: 4 };
  const fernsGround = { src: 'ODF FERNS', n: 3, aerial_n: 0 };
  const usfs = { src: 'USFS FACTS', n: 2, aerial_n: 0 };
  const blm = { src: 'BLM', n: 1, aerial_n: 0 };
  assert.equal(Map.matchesLayer(ferns, 'all'), true);
  assert.equal(Map.matchesLayer(ferns, 'aerial'), true);
  assert.equal(Map.matchesLayer(fernsGround, 'aerial'), false);
  assert.equal(Map.matchesLayer(fernsGround, 'ferns'), true);
  assert.equal(Map.matchesLayer(usfs, 'usfs'), true);
  assert.equal(Map.matchesLayer(blm, 'blm'), true);
  assert.equal(Map.matchesLayer(usfs, 'blm'), false);
  assert.equal(Map.isAerial(ferns), true);
  assert.equal(Map.fillColor(ferns), '#ff5a1f');
  assert.equal(Map.fillColor(fernsGround), '#58a6ff');
  assert.ok(Map.radiusFor(40) > Map.radiusFor(2));
});

test('popup and stats helpers escape text and skip missing fields', () => {
  const html = Map.popupHtml({
    src: 'ODF FERNS',
    n: 10,
    aerial_n: 4,
    acres: 577.8,
    min_yr: 2021,
    max_yr: 2023,
    county: null,
    top_operator: 'A <B> Co',
    top_chemical: null,
  });
  assert.match(html, /ODF FERNS/);
  assert.match(html, /Planned work areas \(not confirmed spraying\): 10<br>Planned by helicopter: 4/);
  assert.match(html, /Years: 2021–2023/);
  assert.match(html, /A &lt;B&gt; Co/);
  assert.doesNotMatch(html, /County:/);
  assert.doesNotMatch(html, /Top chemical/);
  assert.equal(Map.yearSpan(-1, 2018), '2018');
  assert.equal(Map.yearSpan(-1, -1), '');

  const cells = [
    { src: 'ODF FERNS', n: 10, aerial_n: 4, acres: 100 },
    { src: 'BLM', n: 2, aerial_n: 0, acres: 50 },
  ];
  const all = Map.summarize(cells, 'all');
  assert.equal(all.records, 12);
  assert.equal(all.aerial, 4);
  assert.equal(all.acres, 150);
  const aerial = Map.summarize(cells, 'aerial');
  assert.equal(aerial.records, 4);
  assert.equal(aerial.aerial, 4);
  assert.equal(aerial.acres, 100);
  assert.equal(Map.formatStats({ records: 12, aerial: 4, acres: 150 }), '12 mapped work areas and treatments · 4 planned aerial work areas · 150 acres');
  assert.equal(Map.formatStats({ records: 12, aerial: 4, acres: 150 }, 'ferns'), '12 planned work areas · 4 aerial · 150 acres');
  assert.equal(Map.formatStats({ records: 4, aerial: 4, acres: 150 }, 'aerial'), '4 planned aerial work areas');
  assert.equal(
    Map.formatStats({ records: 77423, aerial: 11593, acres: 150 }, 'ferns', { notifications_mapped: 32112, aerial_notifications_mapped: 1738 }),
    '32,112 notifications · 77,423 planned work areas in view · 11,593 aerial · 150 acres'
  );
  assert.equal(
    Map.formatStats({ records: 11593, aerial: 11593, acres: 150 }, 'aerial', { notifications_mapped: 32112, aerial_notifications_mapped: 1738 }),
    '1,738 aerial notifications · 11,593 planned aerial work areas in view'
  );
});

test('embed snippet reflects the current Oregon view', () => {
  const html = Map.embedSnippet({
    origin: 'https://www.spraymapca.org',
    pathname: '/states/oregon/',
    region: 'coast-range',
    layer: 'aerial',
    ll: { lat: 44.35, lon: -123.65 },
    z: 8,
  });
  assert.match(html, /<iframe src="https:\/\/www\.spraymapca\.org\/states\/oregon\/\?/);
  assert.match(html, /region=coast-range/);
  assert.match(html, /layer=aerial/);
  assert.match(html, /ll=44\.3500,-123\.6500/);
  assert.match(html, /z=8/);
  assert.match(html, /embed=1/);
  assert.doesNotMatch(html, /base=/);
  assert.match(html, /title="SprayMap Oregon Coast Range"/);

  const topoHtml = Map.embedSnippet({
    origin: 'https://www.spraymapca.org',
    pathname: '/states/oregon/',
    region: 'coast-range',
    base: 'topo',
  });
  assert.match(topoHtml, /region=coast-range/);
  assert.match(topoHtml, /base=topo/);
  assert.match(topoHtml, /embed=1/);
});

test('Oregon page loads the shared state map, switcher, and preserved metadata', () => {
  const html = fs.readFileSync(path.join(root, '..', 'states', 'oregon', 'index.html'), 'utf8');
  assert.match(html, /rel="canonical" href="https:\/\/www\.spraymapca\.org\/states\/oregon\/"/);
  assert.match(html, /og:image" content="https:\/\/www\.spraymapca\.org\/states\/maps\/or-v2\.png"/);
  assert.match(html, /src="\/js\/us-states\.js"/);
  assert.match(html, /src="\/js\/state-switcher\.js"/);
  assert.match(html, /data-state-switcher="open"/);
  assert.match(html, /<script src="\/js\/state-app\.js" data-state="OR"><\/script>/);
  assert.match(html, /32,112 notifications/);
  assert.doesNotMatch(html, /the map counts each work area as a record/);
  assert.match(html, /9\.34M lbs/);
  assert.match(html, /Sources: USGS PNSP/);
  assert.match(html, /https:\/\/www\.spraymapca\.org\/states\/oregon\//);
});

test('Oregon iframe embedding is not blocked by site headers', () => {
  const vercel = JSON.parse(fs.readFileSync(path.join(root, '..', 'vercel.json'), 'utf8'));
  const blob = JSON.stringify(vercel);
  assert.doesNotMatch(blob, /X-Frame-Options/i);
  assert.doesNotMatch(blob, /frame-ancestors\s+'none'/i);
  assert.doesNotMatch(blob, /frame-ancestors\s+'self'/i);
  const oregon = (vercel.headers || []).filter((row) => String(row.source || '').includes('/states/oregon'));
  assert.ok(oregon.length >= 1);
  const csp = oregon.flatMap((row) => row.headers || []).find((h) => h.key === 'Content-Security-Policy');
  assert.ok(csp);
  assert.match(csp.value, /frame-ancestors \*/);

  const middleware = fs.readFileSync(path.join(root, '..', 'middleware.js'), 'utf8');
  assert.match(middleware, /matcher:\s*\['\/'\]/);
  assert.doesNotMatch(middleware, /X-Frame-Options/i);
  assert.doesNotMatch(middleware, /frame-ancestors/i);
});

test('embed hides the page panels that would push the map out of view', () => {
  const css = fs.readFileSync(new URL('../css/site-tabs.css', import.meta.url), 'utf8');
  const app = fs.readFileSync(new URL('./state-app.js', import.meta.url), 'utf8');
  assert.match(css, /html\.embed #nav,html\.embed #donateBubble,html\.embed #newBubble,html\.embed #homeview\{display:none!important\}/);
  assert.match(app, /if \(EMBED\) html\.classList\.add\('embed'\)/);
  assert.match(app, /parseBase\(q\('base'\)\)/);
  assert.match(app, /layers: \[startLayer\]/);
  const home = fs.readFileSync(path.join(root, '..', 'index.html'), 'utf8');
  assert.match(home, /DEEPLINK&&DEEPLINK\.base==='topo'/);
  assert.match(home, /layers:\[startBase\]/);
});
