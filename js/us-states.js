/* Fifty-state catalog and preference helpers.
   California lives on the live map at /. Every other state has a page at
   /states/<slug>/. The preference cookie is what Edge Middleware can read;
   localStorage is the same choice for the switcher UI. */
(function (root) {
  var COOKIE = 'spraymap_state';
  var STORAGE = 'spraymap_state';
  var MAX_AGE = 60 * 60 * 24 * 365;

  var STATES = [
    { code: 'AL', slug: 'alabama', name: 'Alabama' },
    { code: 'AK', slug: 'alaska', name: 'Alaska' },
    { code: 'AZ', slug: 'arizona', name: 'Arizona' },
    { code: 'AR', slug: 'arkansas', name: 'Arkansas' },
    { code: 'CA', slug: 'california', name: 'California' },
    { code: 'CO', slug: 'colorado', name: 'Colorado' },
    { code: 'CT', slug: 'connecticut', name: 'Connecticut' },
    { code: 'DE', slug: 'delaware', name: 'Delaware' },
    { code: 'FL', slug: 'florida', name: 'Florida' },
    { code: 'GA', slug: 'georgia', name: 'Georgia' },
    { code: 'HI', slug: 'hawaii', name: 'Hawaii' },
    { code: 'ID', slug: 'idaho', name: 'Idaho' },
    { code: 'IL', slug: 'illinois', name: 'Illinois' },
    { code: 'IN', slug: 'indiana', name: 'Indiana' },
    { code: 'IA', slug: 'iowa', name: 'Iowa' },
    { code: 'KS', slug: 'kansas', name: 'Kansas' },
    { code: 'KY', slug: 'kentucky', name: 'Kentucky' },
    { code: 'LA', slug: 'louisiana', name: 'Louisiana' },
    { code: 'ME', slug: 'maine', name: 'Maine' },
    { code: 'MD', slug: 'maryland', name: 'Maryland' },
    { code: 'MA', slug: 'massachusetts', name: 'Massachusetts' },
    { code: 'MI', slug: 'michigan', name: 'Michigan' },
    { code: 'MN', slug: 'minnesota', name: 'Minnesota' },
    { code: 'MS', slug: 'mississippi', name: 'Mississippi' },
    { code: 'MO', slug: 'missouri', name: 'Missouri' },
    { code: 'MT', slug: 'montana', name: 'Montana' },
    { code: 'NE', slug: 'nebraska', name: 'Nebraska' },
    { code: 'NV', slug: 'nevada', name: 'Nevada' },
    { code: 'NH', slug: 'new-hampshire', name: 'New Hampshire' },
    { code: 'NJ', slug: 'new-jersey', name: 'New Jersey' },
    { code: 'NM', slug: 'new-mexico', name: 'New Mexico' },
    { code: 'NY', slug: 'new-york', name: 'New York' },
    { code: 'NC', slug: 'north-carolina', name: 'North Carolina' },
    { code: 'ND', slug: 'north-dakota', name: 'North Dakota' },
    { code: 'OH', slug: 'ohio', name: 'Ohio' },
    { code: 'OK', slug: 'oklahoma', name: 'Oklahoma' },
    { code: 'OR', slug: 'oregon', name: 'Oregon' },
    { code: 'PA', slug: 'pennsylvania', name: 'Pennsylvania' },
    { code: 'RI', slug: 'rhode-island', name: 'Rhode Island' },
    { code: 'SC', slug: 'south-carolina', name: 'South Carolina' },
    { code: 'SD', slug: 'south-dakota', name: 'South Dakota' },
    { code: 'TN', slug: 'tennessee', name: 'Tennessee' },
    { code: 'TX', slug: 'texas', name: 'Texas' },
    { code: 'UT', slug: 'utah', name: 'Utah' },
    { code: 'VT', slug: 'vermont', name: 'Vermont' },
    { code: 'VA', slug: 'virginia', name: 'Virginia' },
    { code: 'WA', slug: 'washington', name: 'Washington' },
    { code: 'WV', slug: 'west-virginia', name: 'West Virginia' },
    { code: 'WI', slug: 'wisconsin', name: 'Wisconsin' },
    { code: 'WY', slug: 'wyoming', name: 'Wyoming' }
  ];

  var BY_CODE = {};
  var BY_SLUG = {};
  var BY_NAME = {};
  STATES.forEach(function (s) {
    BY_CODE[s.code] = s;
    BY_SLUG[s.slug] = s;
    BY_NAME[s.name.toLowerCase()] = s;
  });

  function resolve(value) {
    if (value == null) return null;
    var raw = String(value).trim();
    if (!raw) return null;
    var upper = raw.toUpperCase();
    if (BY_CODE[upper]) return BY_CODE[upper];
    var slug = raw.toLowerCase().replace(/[_\s]+/g, '-');
    if (BY_SLUG[slug]) return BY_SLUG[slug];
    if (BY_NAME[raw.toLowerCase()]) return BY_NAME[raw.toLowerCase()];
    return null;
  }

  function hrefFor(state) {
    var s = typeof state === 'string' ? resolve(state) : state;
    if (!s) return '/?state=ca';
    if (s.code === 'CA') return '/?state=ca';
    return '/states/' + s.slug + '/';
  }

  function parseCookie(header, name) {
    var src = String(header || '');
    var parts = src.split(';');
    for (var i = 0; i < parts.length; i++) {
      var piece = parts[i].trim();
      if (!piece) continue;
      var eq = piece.indexOf('=');
      var key = eq === -1 ? piece : piece.slice(0, eq).trim();
      if (key !== name) continue;
      var val = eq === -1 ? '' : piece.slice(eq + 1).trim();
      try { return decodeURIComponent(val); } catch (e) { return val; }
    }
    return '';
  }

  function cookieHeader(code, secure) {
    var s = resolve(code);
    if (!s) return '';
    var out = COOKIE + '=' + encodeURIComponent(s.code.toLowerCase()) +
      '; Path=/; Max-Age=' + MAX_AGE + '; SameSite=Lax';
    if (secure) out += '; Secure';
    return out;
  }

  function readPreference(doc, storage) {
    var fromCookie = '';
    try { fromCookie = parseCookie(doc && doc.cookie, COOKIE); } catch (e) {}
    var hit = resolve(fromCookie);
    if (hit) return hit;
    try {
      if (storage) hit = resolve(storage.getItem(STORAGE));
    } catch (e) {}
    return hit || null;
  }

  function writePreference(code, doc, storage, loc) {
    var s = resolve(code);
    if (!s) return null;
    var secure = !!(loc && loc.protocol === 'https:');
    try { if (doc) doc.cookie = cookieHeader(s.code, secure); } catch (e) {}
    try { if (storage) storage.setItem(STORAGE, s.code.toLowerCase()); } catch (e) {}
    return s;
  }

  function currentFromPath(pathname) {
    var path = String(pathname || '/');
    if (path === '/' || path === '/index.html') return BY_CODE.CA;
    var m = path.match(/^\/states\/([a-z0-9-]+)\/?$/i);
    if (!m) return null;
    return BY_SLUG[m[1].toLowerCase()] || null;
  }

  function queryMap(search) {
    var out = {};
    var s = String(search || '');
    if (s.charAt(0) === '?') s = s.slice(1);
    if (!s) return out;
    s.split('&').forEach(function (pair) {
      if (!pair) return;
      var eq = pair.indexOf('=');
      var key = decodeURIComponent((eq === -1 ? pair : pair.slice(0, eq)).replace(/\+/g, ' '));
      var val = eq === -1 ? '' : decodeURIComponent(pair.slice(eq + 1).replace(/\+/g, ' '));
      if (key) out[key] = val;
    });
    return out;
  }

  function isBareHome(search) {
    var q = queryMap(search);
    var keys = Object.keys(q);
    if (!keys.length) return true;
    return keys.length === 1 && keys[0] === 'state';
  }

  function hasCaliforniaDeepLink(search) {
    var q = queryMap(search);
    var keys = ['tab', 'county', 'region', 'place', 'll', 'method', 'donate', 'embed', 'base'];
    for (var i = 0; i < keys.length; i++) {
      if (Object.prototype.hasOwnProperty.call(q, keys[i])) return true;
    }
    return false;
  }

  root.SprayStates = {
    COOKIE: COOKIE,
    STORAGE: STORAGE,
    STATES: STATES,
    resolve: resolve,
    hrefFor: hrefFor,
    parseCookie: parseCookie,
    cookieHeader: cookieHeader,
    readPreference: readPreference,
    writePreference: writePreference,
    currentFromPath: currentFromPath,
    isBareHome: isBareHome,
    hasCaliforniaDeepLink: hasCaliforniaDeepLink
  };
})(typeof globalThis !== 'undefined' ? globalThis : this);
