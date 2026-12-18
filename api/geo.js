// Visitor location for the map's first view. Vercel sets these headers on the
// request; nothing here calls a geolocation service or reads the IP address.
// The response is private and uncached so one visitor's city is never stored
// and served to the next.
//
// Local `vercel dev` and a plain static server leave the headers empty. The
// map treats that like "not in California" and keeps the statewide view.

export const config = { runtime: 'edge' };

function clean(value) {
  if (value == null) return '';
  return String(value).trim();
}

function num(value) {
  const s = clean(value);
  if (!s) return null;
  const n = Number(s);
  return Number.isFinite(n) ? n : null;
}

function decodeCity(value) {
  const s = clean(value);
  if (!s) return null;
  try { return decodeURIComponent(s.replace(/\+/g, ' ')); }
  catch (e) { return s; }
}

export function geoPayload(headerGet) {
  const get = typeof headerGet === 'function' ? headerGet : function () { return ''; };
  const country = clean(get('x-vercel-ip-country')).toUpperCase();
  const region = clean(get('x-vercel-ip-country-region')).toUpperCase();
  return {
    lat: num(get('x-vercel-ip-latitude')),
    lon: num(get('x-vercel-ip-longitude')),
    country: country || null,
    region: region || null,
    city: decodeCity(get('x-vercel-ip-city')),
  };
}

const HEADERS = {
  'Content-Type': 'application/json; charset=utf-8',
  'Cache-Control': 'no-store, private',
  'Allow': 'GET, HEAD',
};

export default function handler(request) {
  if (!request || (request.method !== 'GET' && request.method !== 'HEAD')) {
    return new Response(JSON.stringify({ error: 'GET only' }), { status: 405, headers: HEADERS });
  }
  const body = geoPayload(function (name) { return request.headers.get(name); });
  if (request.method === 'HEAD') return new Response(null, { status: 200, headers: HEADERS });
  return new Response(JSON.stringify(body), { status: 200, headers: HEADERS });
}
