/* Public spray-log table: reachable, totals visible, kept out of spray totals. */
import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
const read = (p) => fs.readFileSync(path.join(root, p), 'utf8');

test('spray-log page states mix gallons, totals, and the March 2026 product note', () => {
  const page = read('spray-logs/index.html');
  const summary = JSON.parse(read('data/spray-logs/summary.json'));
  const source = summary.sources.find((item) => item.id === 'metrolink-row-2022-2026');
  assert.ok(source, 'Metrolink spray-log source');
  assert.match(page, /Gallons of mix are diluted spray/);
  assert.match(page, /not product amounts and not active-ingredient amounts/);
  assert.match(page, /not part of the spray totals/);
  assert.match(page, /Acre totals add up every entry, so ground treated more than once is counted each time/);
  assert.match(page, /March 2026 pre-emergent/);
  assert.match(page, /A separate contractor record for this campaign gives product amounts, which are kept in SprayMap's records/);
  assert.match(page, /This release is partial/);
  assert.doesNotMatch(page, /counted in the site spray totals/);
  assert.doesNotMatch(page, /Mileposts are not mapped/);
  assert.equal((page.match(/December 29, 2026/g) || []).length, 1);
  assert.match(page, /By campaign/);
  assert.match(page, /By line/);
  assert.equal(source.totals.entries, 517);
  assert.equal(source.totals.mix_gallons, 551815);
  assert.match(page, /551,815/);
  assert.match(page, />517</);
  for (const campaign of source.campaigns) {
    assert.match(page, new RegExp(campaign.label.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')));
  }
  for (const line of source.lines) {
    assert.match(page, new RegExp(line.line.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')));
  }
  assert.doesNotMatch(page, /start_mp|end_mp|Quality Sprayers|Herzog|WD214|staging\./);
  assert.doesNotMatch(page, /\bMP\s*\d/);
  assert.match(page, /href="\/data\/spray-logs\/entries\.csv"/);
  assert.match(page, /rel="canonical" href="https:\/\/www\.spraymapca\.org\/spray-logs\/"/);
});

test('home and source data link to the spray-log page', () => {
  const home = read('index.html');
  assert.match(home, /href="\/spray-logs\/"/);
  assert.match(home, /Spray logs/);
});

test('sitemap lists the spray-log page', () => {
  assert.match(read('sitemap.xml'), /https:\/\/www\.spraymapca\.org\/spray-logs\//);
});
