import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.dirname(fileURLToPath(import.meta.url));
const repo = path.join(root, '..');
const context = { URL };
vm.createContext(context);
vm.runInContext(fs.readFileSync(new URL('./partners.js', import.meta.url), 'utf8'), context);
const Partners = context.SprayPartners;

test('committed partners.json lists only consented organizations with required fields', () => {
  const data = JSON.parse(fs.readFileSync(path.join(repo, 'data', 'partners.json'), 'utf8'));
  assert.equal(Array.isArray(data), true);
  const listed = Partners.listedPartners(data);
  assert.equal(listed.length, 7);
  assert.equal(listed.map((p) => p.slug).join(','), 'coast-range-association,protect-tahoe,poison-free-malibu,epic,nature-rights-council,no-poison-california,battle-creek-alliance');
  for (const entry of data) {
    assert.equal(typeof entry.listed, 'boolean', entry.slug || entry.name || 'entry');
    if (entry.listed) {
      assert.ok(entry.consent_note, entry.slug);
      assert.ok(entry.url, entry.slug);
    }
  }
  assert.equal(listed[0].url, 'https://coastrange.org/');
  assert.equal(listed[0].logo, '/images/partners/coast-range-association.png');
  assert.equal(listed[0].logo_dark, '/images/partners/coast-range-association-on-dark.png');
  assert.equal(listed[0].thumbnail, '/images/partners/coast-range-association.png');
  assert.equal(fs.existsSync(path.join(repo, 'images', 'partners', 'coast-range-association.png')), true);
  assert.equal(fs.existsSync(path.join(repo, 'images', 'partners', 'coast-range-association-on-dark.png')), true);
  assert.equal(listed[1].url, 'https://protecttahoe.com/');
  assert.equal(listed[1].logo, '/images/partners/protect-tahoe.png');
  assert.equal(listed[1].logo_dark, '/images/partners/protect-tahoe-on-dark.png');
  assert.equal(listed[1].thumbnail, '/images/partners/protect-tahoe-thumb.png');
  assert.equal(listed[1].thumbnail_dark, '/images/partners/protect-tahoe-thumb-on-dark.png');
  assert.equal(listed[1].plate_dark, false);
  assert.equal(fs.existsSync(path.join(repo, 'images', 'partners', 'protect-tahoe.png')), true);
  assert.equal(fs.existsSync(path.join(repo, 'images', 'partners', 'protect-tahoe-thumb.png')), true);
  assert.equal(fs.existsSync(path.join(repo, 'images', 'partners', 'protect-tahoe-on-dark.png')), true);
  assert.equal(fs.existsSync(path.join(repo, 'images', 'partners', 'protect-tahoe-thumb-on-dark.png')), true);
  assert.equal(listed[2].url, 'https://poisonfreemalibu.org/');
  assert.equal(listed[2].logo, '/images/partners/poison-free-malibu.png');
  assert.equal(fs.existsSync(path.join(repo, 'images', 'partners', 'poison-free-malibu.png')), true);
  assert.equal(listed[3].url, 'https://www.wildcalifornia.org/');
  assert.equal(listed[3].logo, '/images/partners/epic.png');
  assert.equal(listed[3].logo_dark, '/images/partners/epic-on-dark.png');
  assert.equal(listed[3].thumbnail, '/images/partners/epic-thumb.png');
  assert.equal(listed[3].thumbnail_dark, '/images/partners/epic-thumb-on-dark.png');
  assert.equal(listed[3].map_url, 'https://www.spraymapca.org/?county=Humboldt');
  assert.equal(fs.existsSync(path.join(repo, 'images', 'partners', 'epic.png')), true);
  assert.equal(fs.existsSync(path.join(repo, 'images', 'partners', 'epic-on-dark.png')), true);
  assert.equal(fs.existsSync(path.join(repo, 'images', 'partners', 'epic-thumb.png')), true);
  assert.equal(fs.existsSync(path.join(repo, 'images', 'partners', 'epic-thumb-on-dark.png')), true);
  assert.equal(listed[4].url, 'https://naturerightscouncil.org/');
  assert.equal(listed[4].logo, '/images/partners/nature-rights-council.png');
  assert.equal(listed[4].logo_dark, '/images/partners/nature-rights-council-on-dark.png');
  assert.equal(listed[4].thumbnail, '/images/partners/nature-rights-council-thumb.png');
  assert.equal(listed[4].thumbnail_dark, '/images/partners/nature-rights-council-thumb-on-dark.png');
  assert.equal(listed[4].map_url, 'https://www.spraymapca.org/?tab=map&layer=watersheds&scale=huc8&huc=18010209');
  assert.equal(fs.existsSync(path.join(repo, 'images', 'partners', 'nature-rights-council.png')), true);
  assert.equal(fs.existsSync(path.join(repo, 'images', 'partners', 'nature-rights-council-on-dark.png')), true);
  assert.equal(fs.existsSync(path.join(repo, 'images', 'partners', 'nature-rights-council-thumb.png')), true);
  assert.equal(fs.existsSync(path.join(repo, 'images', 'partners', 'nature-rights-council-thumb-on-dark.png')), true);
  assert.equal(listed[5].url, 'https://nopoisonca.org/');
  assert.equal(listed[5].logo, '/images/partners/no-poison-california.png');
  assert.equal(listed[5].logo_dark, '/images/partners/no-poison-california-on-dark.png');
  assert.equal(listed[5].thumbnail, '/images/partners/no-poison-california.png');
  assert.equal(listed[5].thumbnail_dark, '/images/partners/no-poison-california-on-dark.png');
  assert.equal(listed[5].map_url, 'https://www.spraymapca.org/');
  assert.equal(fs.existsSync(path.join(repo, 'images', 'partners', 'no-poison-california.png')), true);
  assert.equal(fs.existsSync(path.join(repo, 'images', 'partners', 'no-poison-california-on-dark.png')), true);
  assert.equal(listed[6].url, 'http://www.thebattlecreekalliance.org/');
  assert.equal(listed[6].map_url, 'https://www.spraymapca.org/?tab=map&layer=watersheds&scale=huc8&huc=18020153');
});

test('listedPartners keeps only consented http(s) entries', () => {
  const listed = Partners.listedPartners([
    { slug: 'skip-me', name: 'Hidden Org', url: 'https://example.com/', listed: false },
    { slug: 'bad-url', name: 'Bad Url', url: 'javascript:alert(1)', listed: true },
    { slug: 'ok', name: 'Visible Org', url: 'https://example.org/about', logo: 'images/partners/ok.svg', thumbnail: 'images/partners/ok-thumb.png', logo_dark: 'images/partners/ok-on-dark.png', plate_dark: true, area: 'Demo', blurb: 'A line.', map_url: '/states/oregon/', listed: true },
    { name: 'No consent flag', url: 'https://example.net/', listed: 'true' },
  ]);
  assert.equal(listed.length, 1);
  assert.equal(listed[0].name, 'Visible Org');
  assert.equal(listed[0].url, 'https://example.org/about');
  assert.equal(listed[0].logo, '/images/partners/ok.svg');
  assert.equal(listed[0].thumbnail, '/images/partners/ok-thumb.png');
  assert.equal(listed[0].logo_dark, '/images/partners/ok-on-dark.png');
  assert.equal(listed[0].thumbnail_dark, '/images/partners/ok-on-dark.png');
  assert.equal(listed[0].plate_dark, true);
  assert.equal(listed[0].map_url, '/states/oregon/');
});

test('logo paths stay under images/partners and initials fall back cleanly', () => {
  assert.equal(Partners.safeLogo('../secret.png', 'x'), '');
  assert.equal(Partners.safeLogo('images/partners/ok.png', 'ok'), '/images/partners/ok.png');
  assert.equal(Partners.initials('Example Watershed Group'), 'EG');
  assert.equal(Partners.initials('Solo'), 'SO');
});

test('partner strip motion helpers stay still when logos fit and pace a long loop calmly', () => {
  assert.equal(Partners.stripNeedsMotion(400, 400), false);
  assert.equal(Partners.stripNeedsMotion(401, 400), false);
  assert.equal(Partners.stripNeedsMotion(402, 400), true);
  assert.equal(Partners.marqueeDurationMs(0, 36), 0);
  assert.equal(Partners.marqueeDurationMs(360, 36), 12000);
  assert.equal(Partners.marqueeDurationMs(1800, 36), 50000);
});

test('homepage strip stays on one row, loops only when needed, and leaves /partners/ unchanged', () => {
  const home = fs.readFileSync(path.join(repo, 'index.html'), 'utf8');
  const js = fs.readFileSync(path.join(repo, 'js', 'partners.js'), 'utf8');
  const page = fs.readFileSync(path.join(repo, 'partners', 'index.html'), 'utf8');
  assert.match(home, /flex-wrap:nowrap/);
  assert.match(home, /partner-marquee/);
  assert.match(home, /data-moving=true/);
  assert.match(home, /data-paused=true/);
  assert.match(home, /data-manual=true/);
  assert.match(home, /prefers-reduced-motion:reduce/);
  assert.match(home, /overflow:hidden/);
  assert.match(js, /See all partners/);
  assert.match(js, /data-clone-set/);
  assert.match(js, /aria-hidden/);
  assert.match(js, /tabindex/);
  assert.match(js, /prefers-reduced-motion: reduce/);
  assert.match(js, /pointerdown/);
  assert.match(js, /focusin/);
  assert.match(js, /revealFocusedLogo/);
  assert.match(js, /scrollIntoView/);
  assert.match(js, /ResizeObserver/);
  assert.doesNotMatch(page, /partner-marquee/);
  assert.doesNotMatch(page, /data-moving/);
});

test('homepage and partners page include the shared data hooks and nav link', () => {
  const home = fs.readFileSync(path.join(repo, 'index.html'), 'utf8');
  const page = fs.readFileSync(path.join(repo, 'partners', 'index.html'), 'utf8');
  assert.match(home, /js\/partners\.js/);
  assert.match(home, /data-partners-strip/);
  assert.match(home, /href="\/partners\/"/);
  assert.match(fs.readFileSync(path.join(repo, 'js', 'partners.js'), 'utf8'), /See all partners/);
  assert.match(page, /data-partners-page/);
  assert.match(page, /data-partners-empty/);
  assert.match(page, /spraymapca@gmail\.com/);
  assert.match(page, /og:image" content="https:\/\/www\.spraymapca\.org\/og\.png(\?v=[\w-]+)?"/);
  assert.match(page, /rel="canonical" href="https:\/\/www\.spraymapca\.org\/partners\/"/);
  assert.match(fs.readFileSync(path.join(repo, 'data', 'partners.README.md'), 'utf8'), /listed/);
  assert.match(fs.readFileSync(path.join(repo, 'data', 'partners.README.md'), 'utf8'), /thumbnail/);
  assert.match(home, /partner-logo-img/);
  assert.match(page, /prefers-color-scheme:dark/);
});
