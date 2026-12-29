/* Checks on the chemical pages and the files search engines read. No network, no database. */
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
const read = (p) => fs.readFileSync(path.join(root, p), 'utf8');
const data = JSON.parse(read('data/chemical_pages/chemicals.json'));
const slugs = Object.keys(data.chemicals);
const mapped = ['glyphosate', 'atrazine', 'simazine', 'triclopyr', '2-4-d', 'dicamba', 'paraquat', 'glufosinate'];
const fresh = slugs.filter((s) => !mapped.includes(s));
const total = (c) => Object.values(c.counties || {}).reduce((a, v) => a + v[0].reduce((x, y) => x + y, 0), 0);
const fmt = (n) => n.toLocaleString('en-US');

test('each page states the stored count, and its county table adds up to it', () => {
  for (const s of fresh) {
    const h = read(`chemicals/${s}/index.html`);
    const n = total(data.chemicals[s]);
    if (n < 500) continue;
    assert.ok(h.includes(`main ingredient in ${fmt(n)} pesticide applications`), s);
    const table = h.split('used in California?</h2>')[1].split('</table>')[0];
    const sum = [...table.matchAll(/<tr><th scope="row">[^<]+<\/th><td>([\d,]+)<\/td>/g)].reduce((a, m) => a + Number(m[1].replace(/,/g, '')), 0);
    assert.equal(sum, n, s);
    const years = h.split('is used each year?</h2>')[1].split('</table>')[0];
    assert.equal([...years.matchAll(/<th scope="row">\d{4}<\/th><td>([\d,]+)<\/td>/g)].reduce((a, m) => a + Number(m[1].replace(/,/g, '')), 0), n, s);
  }
});

test('month and method tallies add up to the same count', () => {
  const sum = (o) => Object.values(o || {}).reduce((a, b) => a + b, 0);
  for (const s of slugs) {
    const c = data.chemicals[s];
    assert.equal(sum(c.months), total(c), s);
    assert.equal(sum(c.methods), total(c), s);
  }
});

test('the pages count use and make no health, safety or science claim', () => {
  const claim = /\b(cancer|carcinogen|toxic|poison|harmful|hazard|dangerous|risk|safe to|unsafe|banned|endocrine|neuro|parkinson|disease risk|illness|contaminat|retract|wol(?:f|ves))/i;
  for (const s of fresh) {
    const h = read(`chemicals/${s}/index.html`).replace(/<script[\s\S]*?<\/script>/g, '')
      .replace(/<h3>Products it was reported in<\/h3>[\s\S]*?<\/table>/, '').replace(/<[^>]+>/g, ' ');
    assert.doesNotMatch(h, claim, s);
  }
});

test('structured data parses and every link to our own site opens a file', () => {
  const seen = new Map();
  for (const s of fresh) {
    const h = read(`chemicals/${s}/index.html`);
    const ld = JSON.parse(h.match(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/)[1]);
    const set = ld['@graph'].find((x) => x['@type'] === 'Dataset');
    assert.ok(set.description.length >= 50, s);
    for (const d of set.distribution) seen.set(new URL(d.contentUrl).pathname, s);
    for (const m of h.matchAll(/(?:href|content)="(?:https:\/\/www\.spraymapca\.org)?(\/[^"?#]*)/g)) seen.set(m[1], s);
  }
  for (const [p, s] of seen) {
    const f = path.join(root, decodeURIComponent(p));
    assert.ok(fs.existsSync(p.endsWith('/') ? path.join(f, 'index.html') : f), `${s} links to ${p}`);
  }
});

test('the sitemap lists real public pages only', () => {
  const urls = [...read('sitemap.xml').matchAll(/<loc>https:\/\/www\.spraymapca\.org\/([^<]*)<\/loc>/g)].map((m) => m[1]);
  assert.equal(new Set(urls).size, urls.length);
  for (const s of slugs) assert.ok(urls.includes(`chemicals/${s}/`), s);
  for (const u of urls) {
    const h = read(u + 'index.html');
    assert.doesNotMatch(h.slice(0, 20000), /name="robots"[^>]*noindex/, u);
    assert.doesNotMatch(u, /wol(f|ves)|records-requests|outreach|api\//);
  }
  assert.match(read('robots.txt'), /^Sitemap: https:\/\/www\.spraymapca\.org\/sitemap\.xml$/m);
  for (const f of ['robots.txt', 'llms.txt', 'sitemap.xml']) assert.doesNotMatch(read(f), /wol(f|ves)/i, f);
});
