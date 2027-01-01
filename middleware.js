/* Home-page routing and social-card copy.
 *
 * Link-preview scrapers (Facebook, X/Twitter, LinkedIn, Slack, Discord, iMessage, search bots) read the
 * page's <meta> tags and never run JavaScript, so a static "N million applications" goes stale every time
 * data is loaded. For those bots this middleware asks the database for the live mapped-application total
 * (public map_totals() over the public map_agg view), writes it into the description and og:description
 * tags, and returns the page with HTTP 200. Crawlers are never geo-redirected.
 *
 * People landing on a bare / can be sent to their US state's map using Vercel's geolocation headers.
 * California stays the default when the visitor is in CA, outside the US, or location is unknown.
 * An explicit ?state= choice, or the spraymap_state cookie set by the switcher, always wins.
 *
 * Fails open: any error, and the static page is served as-is.
 */
export const config = { matcher: ['/'] };

const BOT = /facebookexternalhit|Facebot|Twitterbot|LinkedInBot|Slackbot|Discordbot|WhatsApp|TelegramBot|Pinterestbot|redditbot|Embedly|Applebot|Googlebot|bingbot|DuckDuckBot|Mastodon|Bluesky|SkypeUriPreview|iMessage/i;
// AI assistants fetch pages under names without "bot" in them when a person asks a question (ChatGPT-User, Claude-User).
const AI_READER = /(?:ChatGPT|Claude|Perplexity|MistralAI|Cohere|DuckAssist|Gemini|Exa|Kagi|You)-?User|Google-(?:Extended|InspectionTool|Read-Aloud|NotebookLM|Agent|CloudVertexBot)|GoogleOther|Storebot|FeedFetcher|Meta-External(?:Agent|Fetcher)|anthropic-ai|cohere-ai|DuckAssist|ia_archiver|archive\.org/i;
const CRAWLER = /bot|crawl|spider|slurp|facebookexternalhit|facebot|twitterbot|linkedinbot|embedly|preview|googlebot|bingbot|duckduckbot|applebot|yandex|baidu|semrush|ahrefs|dotbot|petalbot/i;

const COOKIE = 'spraymap_state';
const CA_DEEP = ['tab', 'county', 'region', 'place', 'll', 'method', 'donate', 'embed', 'layer', 'base'];

const SLUG_BY_CODE = {
  AL: 'alabama', AK: 'alaska', AZ: 'arizona', AR: 'arkansas', CA: 'california',
  CO: 'colorado', CT: 'connecticut', DE: 'delaware', FL: 'florida', GA: 'georgia',
  HI: 'hawaii', ID: 'idaho', IL: 'illinois', IN: 'indiana', IA: 'iowa',
  KS: 'kansas', KY: 'kentucky', LA: 'louisiana', ME: 'maine', MD: 'maryland',
  MA: 'massachusetts', MI: 'michigan', MN: 'minnesota', MS: 'mississippi', MO: 'missouri',
  MT: 'montana', NE: 'nebraska', NV: 'nevada', NH: 'new-hampshire', NJ: 'new-jersey',
  NM: 'new-mexico', NY: 'new-york', NC: 'north-carolina', ND: 'north-dakota', OH: 'ohio',
  OK: 'oklahoma', OR: 'oregon', PA: 'pennsylvania', RI: 'rhode-island', SC: 'south-carolina',
  SD: 'south-dakota', TN: 'tennessee', TX: 'texas', UT: 'utah', VT: 'vermont',
  VA: 'virginia', WA: 'washington', WV: 'west-virginia', WI: 'wisconsin', WY: 'wyoming',
};

const CODE_BY_SLUG = {};
Object.keys(SLUG_BY_CODE).forEach(function (code) {
  CODE_BY_SLUG[SLUG_BY_CODE[code]] = code;
});

const SB_URL = (typeof process !== 'undefined' && process.env && process.env.SUPABASE_URL) || 'https://aykhwsermojstiyrfcnv.supabase.co';
const SB_KEY = (typeof process !== 'undefined' && process.env && process.env.SUPABASE_ANON_KEY) || 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImF5a2h3c2VybW9qc3RpeXJmY252Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3ODIzNTU3MDIsImV4cCI6MjA5NzkzMTcwMn0.XPBmdHPv0CswsHFynPwhjj3DatzlWIXY2DSPGJOz_WQ';

let cache = { at: 0, mapped: 0 };
const TTL_MS = 60 * 60 * 1000;

export function isCrawler(ua) {
  const s = String(ua || '');
  return BOT.test(s) || CRAWLER.test(s) || AI_READER.test(s);
}

export function resolveState(value) {
  if (value == null) return null;
  const raw = String(value).trim();
  if (!raw) return null;
  const upper = raw.toUpperCase();
  if (SLUG_BY_CODE[upper]) return upper;
  const slug = raw.toLowerCase().replace(/[_\s]+/g, '-');
  if (CODE_BY_SLUG[slug]) return CODE_BY_SLUG[slug];
  const compact = raw.toLowerCase().replace(/[^a-z]/g, '');
  const codes = Object.keys(SLUG_BY_CODE);
  for (let i = 0; i < codes.length; i++) {
    const code = codes[i];
    if (SLUG_BY_CODE[code].replace(/-/g, '') === compact) return code;
  }
  return null;
}

export function parseCookie(header, name) {
  const parts = String(header || '').split(';');
  for (let i = 0; i < parts.length; i++) {
    const piece = parts[i].trim();
    if (!piece) continue;
    const eq = piece.indexOf('=');
    const key = eq === -1 ? piece : piece.slice(0, eq).trim();
    if (key !== name) continue;
    const val = eq === -1 ? '' : piece.slice(eq + 1).trim();
    try { return decodeURIComponent(val); } catch (e) { return val; }
  }
  return '';
}

function cookieHeader(code, secure) {
  let out = COOKIE + '=' + encodeURIComponent(String(code).toLowerCase()) +
    '; Path=/; Max-Age=31536000; SameSite=Lax';
  if (secure) out += '; Secure';
  return out;
}

function hasCaliforniaDeepLink(url) {
  for (let i = 0; i < CA_DEEP.length; i++) {
    if (url.searchParams.get(CA_DEEP[i]) != null) return true;
  }
  return false;
}

function statePath(code) {
  if (!code || code === 'CA') return '/';
  return '/states/' + SLUG_BY_CODE[code] + '/';
}

function redirectResponse(location, cookie, status) {
  const headers = {
    Location: location,
    'Cache-Control': 'private, no-store',
  };
  if (cookie) headers['Set-Cookie'] = cookie;
  return new Response(null, { status: status || 302, headers });
}

/* Decide what a person hitting / should see. Crawlers never call this. */
export function decideHomeRoute(request) {
  const url = new URL(request.url);
  const ua = request.headers.get('user-agent') || '';
  if (isCrawler(ua)) return { action: 'stay', reason: 'crawler' };

  const secure = url.protocol === 'https:';
  const queryState = resolveState(url.searchParams.get('state'));
  if (queryState) {
    const cookie = cookieHeader(queryState, secure);
    if (queryState === 'CA') {
      const next = new URL(url.href);
      next.searchParams.delete('state');
      const dest = next.pathname + next.search + next.hash;
      return { action: 'redirect', location: dest || '/', cookie: cookie, reason: 'query-ca' };
    }
    return { action: 'redirect', location: statePath(queryState), cookie: cookie, reason: 'query-state' };
  }

  if (hasCaliforniaDeepLink(url)) return { action: 'stay', reason: 'deep-link' };

  const saved = resolveState(parseCookie(request.headers.get('cookie'), COOKIE));
  if (saved === 'CA') return { action: 'stay', reason: 'cookie-ca' };
  if (saved) return { action: 'redirect', location: statePath(saved), reason: 'cookie-state' };

  const country = String(request.headers.get('x-vercel-ip-country') || '').trim().toUpperCase();
  const region = resolveState(request.headers.get('x-vercel-ip-country-region'));
  if (country === 'US' && region && region !== 'CA') {
    return { action: 'redirect', location: statePath(region), reason: 'geo' };
  }
  return { action: 'stay', reason: country === 'US' && region === 'CA' ? 'geo-ca' : 'fallback' };
}

async function liveMapped() {
  if (cache.mapped && Date.now() - cache.at < TTL_MS) return cache.mapped;
  try {
    const r = await fetch(SB_URL + '/rest/v1/rpc/map_totals', {
      method: 'POST',
      headers: { apikey: SB_KEY, Authorization: 'Bearer ' + SB_KEY, 'Content-Type': 'application/json' },
      body: '{}',
    });
    if (!r.ok) return cache.mapped;
    const j = await r.json();
    const n = Number(j && j.mapped);
    if (n > 1000000) cache = { at: Date.now(), mapped: n };
  } catch (e) { /* fail open */ }
  return cache.mapped;
}

function millions(n) {
  const m = n / 1e6;
  const s = m >= 10 ? m.toFixed(1).replace(/\.0$/, '') : m.toFixed(1);
  return s + ' million';
}

async function botHome(request) {
  const ua = request.headers.get('user-agent') || '';
  if (!BOT.test(ua)) return;
  const n = await liveMapped();
  if (!n) return;
  const origin = new URL(request.url).origin;
  const page = await fetch(origin + '/index.html', { headers: { 'x-spraymap-mw': '1' } });
  if (!page.ok) return;
  let html = await page.text();
  const txt = millions(n);
  html = html
    .replace(/(content="Interactive map of )[\d.,]+ million/, '$1' + txt)
    .replace(/(content=")[\d.,]+ million( reported pesticide applications mapped)/, '$1' + txt + '$2');
  return new Response(html, {
    status: 200,
    headers: {
      'content-type': 'text/html; charset=utf-8',
      'cache-control': 'public, max-age=0, s-maxage=3600',
      'x-spraymap-live-count': String(n),
    },
  });
}

export default async function middleware(request) {
  try {
    const ua = request.headers.get('user-agent') || '';
    if (isCrawler(ua)) return botHome(request);

    const decision = decideHomeRoute(request);
    if (decision.action === 'redirect') {
      return redirectResponse(decision.location, decision.cookie);
    }
    return;
  } catch (e) {
    return;
  }
}
