import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import vm from 'node:vm';

const src = fs.readFileSync(new URL('./middleware.js', import.meta.url), 'utf8');
const mod = await import('data:text/javascript;base64,' + Buffer.from(src).toString('base64'));

const context = {};
vm.createContext(context);
vm.runInContext(fs.readFileSync(new URL('./js/us-states.js', import.meta.url), 'utf8'), context);
const States = context.SprayStates;

function req(url, headers) {
  return new Request(url, { headers: headers || {} });
}

test('middleware catalog matches the browser 50-state list', () => {
  for (const state of States.STATES) {
    assert.equal(mod.resolveState(state.code), state.code);
    assert.equal(mod.resolveState(state.slug), state.code);
  }
});

test('California, unknown geo, and non-US visitors stay on /', () => {
  assert.equal(mod.decideHomeRoute(req('https://www.spraymapca.org/')).reason, 'fallback');
  assert.equal(mod.decideHomeRoute(req('https://www.spraymapca.org/', {
    'x-vercel-ip-country': 'US',
    'x-vercel-ip-country-region': 'CA',
  })).action, 'stay');
  assert.equal(mod.decideHomeRoute(req('https://www.spraymapca.org/', {
    'x-vercel-ip-country': 'GB',
    'x-vercel-ip-country-region': 'ENG',
  })).action, 'stay');
  assert.equal(mod.decideHomeRoute(req('https://www.spraymapca.org/', {
    'x-vercel-ip-country': 'US',
  })).action, 'stay');
});

test('first-time US visitors outside California are sent to their state map', () => {
  const tx = mod.decideHomeRoute(req('https://www.spraymapca.org/', {
    'user-agent': 'Mozilla/5.0',
    'x-vercel-ip-country': 'US',
    'x-vercel-ip-country-region': 'TX',
  }));
  assert.deepEqual(tx, { action: 'redirect', location: '/states/texas/', reason: 'geo' });
  const ny = mod.decideHomeRoute(req('https://www.spraymapca.org/', {
    'x-vercel-ip-country': 'us',
    'x-vercel-ip-country-region': 'ny',
  }));
  assert.equal(ny.location, '/states/new-york/');
});

test('explicit ?state= and the preference cookie beat geolocation', () => {
  const chooseCa = mod.decideHomeRoute(req('https://www.spraymapca.org/?state=ca', {
    'x-vercel-ip-country': 'US',
    'x-vercel-ip-country-region': 'TX',
  }));
  assert.equal(chooseCa.action, 'redirect');
  assert.equal(chooseCa.location, '/');
  assert.match(chooseCa.cookie, /spraymap_state=ca/);

  const cookieCa = mod.decideHomeRoute(req('https://www.spraymapca.org/', {
    cookie: 'spraymap_state=ca',
    'x-vercel-ip-country': 'US',
    'x-vercel-ip-country-region': 'TX',
  }));
  assert.equal(cookieCa.action, 'stay');
  assert.equal(cookieCa.reason, 'cookie-ca');

  const queryTx = mod.decideHomeRoute(req('https://www.spraymapca.org/?state=texas', {
    'x-vercel-ip-country': 'US',
    'x-vercel-ip-country-region': 'CA',
  }));
  assert.equal(queryTx.location, '/states/texas/');
  assert.match(queryTx.cookie, /spraymap_state=tx/);
});

test('California deep links are not geo-redirected', () => {
  const deep = mod.decideHomeRoute(req('https://www.spraymapca.org/?county=Plumas', {
    'x-vercel-ip-country': 'US',
    'x-vercel-ip-country-region': 'FL',
  }));
  assert.equal(deep.action, 'stay');
  assert.equal(deep.reason, 'deep-link');
  const layer = mod.decideHomeRoute(req('https://www.spraymapca.org/?tab=map&layer=planned-use', {
    'x-vercel-ip-country': 'US',
    'x-vercel-ip-country-region': 'FL',
  }));
  assert.equal(layer.action, 'stay');
  assert.equal(layer.reason, 'deep-link');
  const base = mod.decideHomeRoute(req('https://www.spraymapca.org/?embed=1&base=topo', {
    'x-vercel-ip-country': 'US',
    'x-vercel-ip-country-region': 'FL',
  }));
  assert.equal(base.action, 'stay');
  assert.equal(base.reason, 'deep-link');
});

test('crawlers stay on / even when geo points at another state', async () => {
  const bots = [
    'Twitterbot/1.0',
    'facebookexternalhit/1.1',
    'LinkedInBot/1.0',
    'Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)',
    'Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko); compatible; ChatGPT-User/1.0; +https://openai.com/bot',
    'Claude-User (claude-code/2.0; +https://support.anthropic.com/)',
    'Mozilla/5.0 AppleWebKit/537.36 (KHTML, like Gecko; compatible; Perplexity-User/1.0; +https://perplexity.ai/perplexity-user)',
    'Mozilla/5.0 (compatible; MistralAI-User/1.0)',
    'Mozilla/5.0 (Linux; Android 6.0.1) Chrome/125 Mobile Safari/537.36 (compatible; GoogleOther)',
    'Mozilla/5.0 (compatible; Google-InspectionTool/1.0;)',
    'meta-externalfetcher/1.1',
  ];
  for (const ua of bots) {
    assert.equal(mod.isCrawler(ua), true, ua);
    const decision = mod.decideHomeRoute(req('https://www.spraymapca.org/', {
      'user-agent': ua,
      'x-vercel-ip-country': 'US',
      'x-vercel-ip-country-region': 'TX',
    }));
    assert.equal(decision.action, 'stay', ua);
  }

  const originalFetch = globalThis.fetch;
  globalThis.fetch = async (url) => {
    if (String(url).includes('map_totals')) {
      return new Response(JSON.stringify({ mapped: 13000000 }), { status: 200 });
    }
    const html = fs.readFileSync(new URL('./index.html', import.meta.url), 'utf8');
    return new Response(html, { status: 200, headers: { 'content-type': 'text/html' } });
  };
  try {
    const res = await mod.default(req('https://www.spraymapca.org/', {
      'user-agent': 'Twitterbot/1.0',
      'x-vercel-ip-country': 'US',
      'x-vercel-ip-country-region': 'TX',
    }));
    assert.equal(res.status, 200);
    const html = await res.text();
    assert.match(html, /og:title/);
    assert.match(html, /SprayMap California/);
    assert.equal(res.headers.get('location'), null);
  } finally {
    globalThis.fetch = originalFetch;
  }
});

test('human geo redirect is a private 302, not a crawler response', async () => {
  const res = await mod.default(req('https://www.spraymapca.org/', {
    'user-agent': 'Mozilla/5.0',
    'x-vercel-ip-country': 'US',
    'x-vercel-ip-country-region': 'CO',
  }));
  assert.equal(res.status, 302);
  assert.equal(res.headers.get('location'), '/states/colorado/');
  assert.match(res.headers.get('cache-control'), /no-store/);
});

test('ordinary browsers are not mistaken for crawlers', () => {
  for (const ua of [
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36',
    'Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.1 Mobile/15E148 Safari/604.1',
    'Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) GSA/340.0 Mobile/15E148 Safari/604.1',
    'Mozilla/5.0 (X11; Linux x64; rv:133.0) Gecko/20100101 Firefox/133.0',
  ]) assert.equal(mod.isCrawler(ua), false, ua);
});
